"""The DailyTask runner (Docs/004-architecture.html).

Reads every apps/<app>/dailytask.json in the registry, checks it, invokes the due tasks' Lambdas in parallel with the standard event,
validates their results, and writes the run where the Daily Tasks tab reads it. It never runs code of its own for an app.

Settings (environment variables, set by Terraform):
  REGISTRY_BUCKET   the shared registry bucket
  RESULTS_BUCKET    the private bucket behind the website's sign-in
  RESULTS_PREFIX    folder for run files, e.g. docs2/dailytasks/data/
  ACCOUNT_ROLES     optional JSON {"<account id>": "<role arn>"} for task Lambdas in another account
"""

from __future__ import annotations

import json
import os
import secrets
import time
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from typing import Any, Protocol

from dailytasks import standard as std

try:  # Lambda's Python runtime ships the time zone database; fall back to Central Standard Time if not
    from zoneinfo import ZoneInfo

    LOCAL_TZ: Any = ZoneInfo("America/Chicago")
except Exception:  # noqa: BLE001
    from datetime import timezone

    LOCAL_TZ = timezone(timedelta(hours=-6))

DEFAULT_TIMEOUT, DEFAULT_KEEP = 60, 30


class Store(Protocol):
    def list_keys(self, bucket: str, prefix: str) -> list[str]: ...
    def get_json(self, bucket: str, key: str) -> Any: ...
    def put_json(self, bucket: str, key: str, value: Any, only_if_new: bool = False) -> bool: ...
    def delete(self, bucket: str, key: str) -> None: ...


class Functions(Protocol):
    def tags(self, arn: str) -> dict[str, str] | None: ...  # None: the function does not exist
    def invoke(self, arn: str, event: dict, timeout: int) -> Any: ...


@dataclass
class Settings:
    registry_bucket: str
    results_bucket: str
    results_prefix: str = "docs2/dailytasks/data/"


@dataclass
class TaskRun:
    app: str
    task: str
    title: str
    status: str
    reason: str = ""
    seconds: float = 0.0
    result: dict | None = None

    def as_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if v not in ("", None)}


@dataclass
class Run:
    run_id: str
    trigger: str
    day: str
    started: str
    finished: str = ""
    apps: dict[str, str] = field(default_factory=dict)  # app -> manifest version (S3 ETag) or "invalid: reason"
    tasks: list[TaskRun] = field(default_factory=list)

    def counts(self) -> dict[str, int]:
        c: dict[str, int] = {}
        for t in self.tasks:
            c[t.status] = c.get(t.status, 0) + 1
        return c

    def summary(self) -> str:
        c = self.counts()
        order = ["ok", "warn", "error", "timeout", "crashed", "invalid", "skipped"]
        parts = [f"{c[s]} {s}" for s in order if c.get(s)]
        return f"DailyTasks {self.day} ({self.trigger}): " + (", ".join(parts) if parts else "no tasks")

    def as_dict(self) -> dict:
        return {"standard": std.STANDARD, "run_id": self.run_id, "trigger": self.trigger, "day": self.day, "started": self.started,
                "finished": self.finished, "summary": self.summary(), "counts": self.counts(), "apps": self.apps,
                "tasks": [t.as_dict() for t in self.tasks]}


def iso(t: datetime) -> str:
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def is_due(task: dict, trigger: str, local_day: date) -> tuple[bool, str]:
    if not task.get("enabled", True):
        return False, "disabled"
    when = task["when"]
    if trigger not in when["on"]:
        return False, f"not set to run on {trigger}"
    if when.get("weekdays_only") and local_day.weekday() >= 5:
        return False, "weekdays only"
    return True, ""


class Runner:
    def __init__(self, settings: Settings, store: Store, functions: Functions, now=lambda: datetime.now(UTC), workers: int = 8, grace: float = 10,
                 events=None):
        self.s, self.store, self.fn, self.now, self.workers, self.grace = settings, store, functions, now, workers, grace
        self.events = events  # list of daily-event/1 dicts -> None; None: no events (tests, or no bus configured)

    def _key(self, *parts: str) -> str:
        return self.s.results_prefix + "/".join(parts)

    def load_manifests(self, run: Run) -> list[tuple[str, dict]]:
        found = []
        for key in sorted(self.store.list_keys(self.s.registry_bucket, "apps/")):
            parts = key.split("/")
            if len(parts) != 3 or parts[2] != "dailytask.json":
                continue
            app = parts[1]
            try:
                m = self.store.get_json(self.s.registry_bucket, key)
            except Exception as exc:  # noqa: BLE001 - one bad manifest must not stop the others
                run.apps[app] = f"invalid: manifest is not readable JSON ({type(exc).__name__})"
                continue
            problems = std.validate_manifest(m, folder_app=app)
            if problems:
                run.apps[app] = "invalid: " + "; ".join(problems[:5])
                continue
            run.apps[app] = "ok"
            found.append((app, m))
        return found

    def _previous(self) -> dict[tuple[str, str], dict]:
        try:
            latest = self.store.get_json(self.s.results_bucket, self._key("latest.json"))
        except Exception:  # noqa: BLE001 - no previous run yet
            return {}
        return {(t["app"], t["task"]): t["result"] for t in latest.get("tasks", []) if t.get("result")}

    def _one(self, run: Run, app: str, task: dict, previous: dict | None) -> TaskRun:
        tr = TaskRun(app, task["task"], task["title"], "skipped")
        timeout = task.get("timeout_seconds", DEFAULT_TIMEOUT)
        try:
            tags = self.fn.tags(task["lambda"])
        except Exception as exc:  # noqa: BLE001
            tr.status, tr.reason = "invalid", f"cannot read the lambda ({type(exc).__name__})"
            return tr
        if tags is None:
            tr.status, tr.reason = "invalid", "lambda not deployed"
            return tr
        why = std.check_tags(tags, app, task["task"])
        if why:
            tr.status, tr.reason = "invalid", why
            return tr
        deadline = iso(self.now() + timedelta(seconds=timeout))
        event = std.make_event(run.run_id, app, task, run.trigger, deadline, previous)
        start = time.monotonic()
        try:
            result = self.fn.invoke(task["lambda"], event, timeout)
        except TimeoutError:
            tr.status, tr.reason = "timeout", f"no result within {timeout} seconds"
            return tr
        except Exception as exc:  # noqa: BLE001
            tr.status, tr.reason = "crashed", str(exc)[:500]
            return tr
        finally:
            tr.seconds = round(time.monotonic() - start, 2)
        problems = std.validate_result(result)
        if problems:
            tr.status, tr.reason = "crashed", "invalid result: " + "; ".join(problems[:3])
            return tr
        tr.status, tr.result = result["status"], result
        return tr

    def run(self, trigger: str) -> dict:
        if trigger not in std.TRIGGERS:
            raise ValueError(f"trigger must be one of {std.TRIGGERS}")
        started = self.now()
        day = started.astimezone(LOCAL_TZ).date()
        run_key = self._key("runs", day.isoformat(), f"{trigger}.json")
        lock_key = self._key("runs", day.isoformat(), f"{trigger}.lock")
        if not self.store.put_json(self.s.results_bucket, lock_key, {"started": iso(started)}, only_if_new=True):
            try:
                done = self.store.get_json(self.s.results_bucket, run_key)
                return {"run_id": done["run_id"], "summary": done["summary"], "repeat": True, "run": done}
            except Exception:  # noqa: BLE001 - locked but not written yet: another run is in progress
                return {"run_id": None, "summary": f"DailyTasks {day} ({trigger}): a run is already in progress", "repeat": True}

        run = Run(f"{day.isoformat()}-{trigger}-{secrets.token_hex(2)}", trigger, day.isoformat(), iso(started))
        previous = self._previous()
        due, keep = [], DEFAULT_KEEP
        for app, m in self.load_manifests(run):
            for t in m["tasks"]:
                keep = max(keep, t.get("keep_days", DEFAULT_KEEP))
                ok, why = is_due(t, trigger, day)
                if ok:
                    due.append((app, t))
                else:
                    run.tasks.append(TaskRun(app, t["task"], t["title"], "skipped", why))

        pool = ThreadPoolExecutor(max_workers=self.workers)
        try:
            futures = [(app, t, pool.submit(self._one, run, app, t, previous.get((app, t["task"])))) for app, t in due]
            for app, t, f in futures:
                limit = t.get("timeout_seconds", DEFAULT_TIMEOUT) + self.grace
                try:
                    run.tasks.append(f.result(timeout=limit))
                except FutureTimeout:
                    run.tasks.append(TaskRun(app, t["task"], t["title"], "timeout", f"no result within {limit:g} seconds"))
        finally:
            pool.shutdown(wait=False, cancel_futures=True)

        run.finished = iso(self.now())
        doc = run.as_dict()
        self.store.put_json(self.s.results_bucket, run_key, doc)
        self.store.put_json(self.s.results_bucket, self._key("latest.json"), doc)
        self._update_index(doc, day, keep)
        self._publish(doc)
        return {"run_id": run.run_id, "summary": run.summary(), "counts": run.counts(), "repeat": False, "run": doc}

    def _publish(self, doc: dict) -> None:
        """Suite events (Docs/003 and the Daily apps' card 004): one per warning task (IU-40) and one for the run. Best effort."""
        if not self.events:
            return
        base = {"spec": "daily-event/1", "source": "dailytasks", "time": doc["finished"], "user": "fred", "origin": "suite", "correlation_id": doc["run_id"]}
        out = [{**base, "id": f"evt-{doc['run_id']}-run", "type": "dailytask.run.finished", "subject": f"dailytasks:run:{doc['run_id']}",
                "data": {"summary": doc["summary"], "counts": doc["counts"], "day": doc["day"], "trigger": doc["trigger"]}}]
        for t in doc["tasks"]:
            if t["status"] in ("warn", "error", "timeout", "crashed"):
                out.append({**base, "id": f"evt-{doc['run_id']}-{t['app']}-{t['task']}", "type": "dailytask.task.warn",
                            "subject": f"dailytasks:task:{t['app']}/{t['task']}",
                            "data": {"app": t["app"], "task": t["task"], "title": t["title"], "status": t["status"],
                                     "summary": ((t.get("result") or {}).get("summary") or t.get("reason") or "")[:300]}})
        try:
            self.events(out)
        except Exception:  # noqa: BLE001, S110 - events are extra: a bus problem must not fail the morning run
            pass

    def _update_index(self, doc: dict, day: date, keep_days: int) -> None:
        key = self._key("index.json")
        try:
            index = self.store.get_json(self.s.results_bucket, key)
        except Exception:  # noqa: BLE001
            index = {"runs": []}
        runs = [r for r in index.get("runs", []) if not (r["day"] == doc["day"] and r["trigger"] == doc["trigger"])]
        runs.append({"day": doc["day"], "trigger": doc["trigger"], "run_id": doc["run_id"], "summary": doc["summary"], "counts": doc["counts"]})
        cutoff = (day - timedelta(days=keep_days)).isoformat()
        for r in [r for r in runs if r["day"] < cutoff]:
            for name in (f"{r['trigger']}.json", f"{r['trigger']}.lock"):
                self.store.delete(self.s.results_bucket, self._key("runs", r["day"], name))
        runs = sorted((r for r in runs if r["day"] >= cutoff), key=lambda r: (r["day"], r["trigger"]), reverse=True)
        self.store.put_json(self.s.results_bucket, key, {"standard": std.STANDARD, "keep_days": keep_days, "runs": runs})


# AWS adapters, used by the Lambda handler. Tests use the same Runner with in-memory stand-ins.

class S3Store:
    def __init__(self, s3):
        self.s3 = s3

    def list_keys(self, bucket, prefix):
        keys, token = [], None
        while True:
            kw = {"Bucket": bucket, "Prefix": prefix, **({"ContinuationToken": token} if token else {})}
            r = self.s3.list_objects_v2(**kw)
            keys += [o["Key"] for o in r.get("Contents", [])]
            token = r.get("NextContinuationToken")
            if not token:
                return keys

    def get_json(self, bucket, key):
        return json.loads(self.s3.get_object(Bucket=bucket, Key=key)["Body"].read())

    def put_json(self, bucket, key, value, only_if_new=False):
        kw = {"Bucket": bucket, "Key": key, "Body": json.dumps(value, default=str).encode(), "ContentType": "application/json",
              "CacheControl": "no-cache", **({"IfNoneMatch": "*"} if only_if_new else {})}
        try:
            self.s3.put_object(**kw)
            return True
        except self.s3.exceptions.ClientError as exc:
            if exc.response.get("Error", {}).get("Code") in ("PreconditionFailed", "ConditionalRequestConflict"):
                return False
            raise

    def delete(self, bucket, key):
        self.s3.delete_object(Bucket=bucket, Key=key)


class LambdaFunctions:
    def __init__(self, client_for):
        self.client_for = client_for  # arn -> boto3 Lambda client (own account or an assumed role)

    def tags(self, arn):
        c = self.client_for(arn)
        try:
            return c.list_tags(Resource=arn).get("Tags", {})
        except c.exceptions.ResourceNotFoundException:
            return None

    def invoke(self, arn, event, timeout):
        from botocore.exceptions import ReadTimeoutError

        try:
            r = self.client_for(arn, timeout).invoke(FunctionName=arn, InvocationType="RequestResponse", Payload=json.dumps(event).encode())
        except ReadTimeoutError as exc:
            raise TimeoutError(str(exc)) from exc
        payload = r["Payload"].read()
        if r.get("FunctionError"):
            raise RuntimeError(payload.decode(errors="replace")[:500])
        return json.loads(payload)


def _client_factory():
    import boto3
    from botocore.config import Config

    roles = json.loads(os.environ.get("ACCOUNT_ROLES") or "{}")
    own = boto3.client("sts").get_caller_identity()["Account"]
    sessions: dict[str, Any] = {}

    def session_for(account):
        if account == own or account not in roles:
            return boto3.Session()
        if account not in sessions:
            c = boto3.client("sts").assume_role(RoleArn=roles[account], RoleSessionName="dailytasks-runner")["Credentials"]
            sessions[account] = boto3.Session(aws_access_key_id=c["AccessKeyId"], aws_secret_access_key=c["SecretAccessKey"], aws_session_token=c["SessionToken"])
        return sessions[account]

    def client_for(arn, timeout=30):
        account = std.ARN_RE.match(arn).group(1)
        cfg = Config(read_timeout=timeout + 5, connect_timeout=5, retries={"max_attempts": 1})
        return session_for(account).client("lambda", region_name="us-east-1", config=cfg)

    return client_for


def handler(event, context):  # Lambda entry point
    import boto3

    trigger = (event or {}).get("trigger", "daily")
    settings = Settings(os.environ["REGISTRY_BUCKET"], os.environ["RESULTS_BUCKET"], os.environ.get("RESULTS_PREFIX", "docs2/dailytasks/data/"))
    bus = os.environ.get("BUS_NAME")

    def send(events):
        c = boto3.client("events")
        for i in range(0, len(events), 10):
            c.put_events(Entries=[{"EventBusName": bus, "Source": "dailytasks", "DetailType": e["type"], "Detail": json.dumps(e)} for e in events[i:i + 10]])

    return Runner(settings, S3Store(boto3.client("s3")), LambdaFunctions(_client_factory()), events=send if bus else None).run(trigger)
