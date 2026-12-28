"""Runner logic with in-memory stand-ins for S3 and Lambda. The live tests (tests/live/) run the same cases against real AWS."""

import copy
import json
import time
from datetime import UTC, datetime

import pytest

from dailytasks import standard as std
from dailytasks.runner import Runner, Settings

ACCT = "111122223333"


def arn(name):
    return f"arn:aws:lambda:us-east-1:{ACCT}:function:{name}"


class MemStore:
    def __init__(self):
        self.objects = {}

    def list_keys(self, bucket, prefix):
        return [k for (b, k) in self.objects if b == bucket and k.startswith(prefix)]

    def get_json(self, bucket, key):
        return copy.deepcopy(json.loads(self.objects[(bucket, key)]))

    def put_json(self, bucket, key, value, only_if_new=False):
        if only_if_new and (bucket, key) in self.objects:
            return False
        self.objects[(bucket, key)] = json.dumps(value, default=str)
        return True

    def delete(self, bucket, key):
        self.objects.pop((bucket, key), None)


class MemFunctions:
    def __init__(self):
        self.funcs = {}
        self.calls = []

    def add(self, name, behavior, app="demo", tasks="t1", standard="dailytask/1"):
        self.funcs[arn(name)] = ({std.TAG_STANDARD: standard, std.TAG_APP: app, std.TAG_TASKS: tasks}, behavior)

    def tags(self, a):
        return self.funcs[a][0] if a in self.funcs else None

    def invoke(self, a, event, timeout):
        self.calls.append((a, event))
        return self.funcs[a][1](event, timeout)


def ok(event, timeout):
    return {"standard": "dailytask/1", "status": "ok", "summary": f"done {event['task']}", "widget": "number", "data": {"value": 1}}


def task(name, fn, on=("mac-login", "daily"), **kw):
    return {"task": name, "title": f"Task {name}", "lambda": arn(fn), "when": {"on": list(on)}, **kw}


def manifest(app, *tasks):
    return {"standard": "dailytask/1", "app": app, "repo": app.title(), "tasks": list(tasks)}


@pytest.fixture
def world():
    store, fns = MemStore(), MemFunctions()
    s = Settings("registry", "results", "docs2/dailytasks/data/")
    clock = {"now": datetime(2026, 12, 28, 14, 0, tzinfo=UTC)}  # Monday 08:00 in St. Louis
    runner = Runner(s, store, fns, now=lambda: clock["now"])
    return store, fns, runner, clock


def put_manifest(store, app, m):
    store.put_json("registry", f"apps/{app}/dailytask.json", m)


def statuses(store, day="2026-12-28", trigger="mac-login"):
    doc = store.get_json("results", f"docs2/dailytasks/data/runs/{day}/{trigger}.json")
    return {(t["app"], t["task"]): (t["status"], t.get("reason", "")) for t in doc["tasks"]}


def test_good_task_runs_and_results_are_published(world):
    store, fns, runner, _ = world
    fns.add("demo-fn", ok)
    put_manifest(store, "demo", manifest("demo", task("t1", "demo-fn", input={"x": 1})))
    out = runner.run("mac-login")
    assert out["counts"] == {"ok": 1} and not out["repeat"]
    assert statuses(store)[("demo", "t1")] == ("ok", "")
    latest = store.get_json("results", "docs2/dailytasks/data/latest.json")
    assert latest["tasks"][0]["result"]["summary"] == "done t1"
    event = fns.calls[0][1]
    assert event["standard"] == "dailytask/1" and event["input"] == {"x": 1} and event["trigger"] == "mac-login"


def test_second_call_same_day_does_not_run_tasks_again(world):
    store, fns, runner, _ = world
    fns.add("demo-fn", ok)
    put_manifest(store, "demo", manifest("demo", task("t1", "demo-fn")))
    first = runner.run("mac-login")
    second = runner.run("mac-login")
    assert second["repeat"] and second["run_id"] == first["run_id"] and len(fns.calls) == 1
    assert first["run"]["tasks"][0]["result"]["summary"] == "done t1" and second["run"]["run_id"] == first["run_id"]


def test_daily_and_mac_login_are_separate_runs(world):
    store, fns, runner, _ = world
    fns.add("demo-fn", ok)
    put_manifest(store, "demo", manifest("demo", task("t1", "demo-fn")))
    runner.run("mac-login")
    runner.run("daily")
    assert len(fns.calls) == 2


def test_untagged_lambda_is_refused_and_never_invoked(world):
    store, fns, runner, _ = world
    fns.add("other-fn", ok, standard="")
    fns.add("wrong-app", ok, app="someone-else")
    fns.add("wrong-task", ok, tasks="other")
    put_manifest(store, "demo", manifest("demo", task("t1", "other-fn"), task("t2", "wrong-app"), task("t3", "wrong-task")))
    runner.run("mac-login")
    st = statuses(store)
    assert st[("demo", "t1")] == ("invalid", "lambda not tagged for dailytask/1")
    assert st[("demo", "t2")][0] == "invalid" and "someone-else" in st[("demo", "t2")][1]
    assert st[("demo", "t3")][0] == "invalid" and "t3" in st[("demo", "t3")][1]
    assert fns.calls == []


def test_missing_lambda_is_reported_plainly(world):
    store, _, runner, _ = world
    put_manifest(store, "demo", manifest("demo", task("t1", "gone-fn")))
    runner.run("mac-login")
    assert statuses(store)[("demo", "t1")] == ("invalid", "lambda not deployed")


def test_one_failure_does_not_stop_others(world):
    store, fns, runner, _ = world

    def boom(event, timeout):
        raise RuntimeError("bad things")

    def garbage(event, timeout):
        return {"hello": "world"}

    def err(event, timeout):
        return {"standard": "dailytask/1", "status": "error", "summary": "could not reach the source"}

    fns.add("boom", boom, tasks="t1")
    fns.add("garbage", garbage, tasks="t2")
    fns.add("err", err, tasks="t3")
    fns.add("good", ok, tasks="t4")
    put_manifest(store, "demo", manifest("demo", task("t1", "boom"), task("t2", "garbage"), task("t3", "err"), task("t4", "good")))
    runner.run("mac-login")
    st = statuses(store)
    assert st[("demo", "t1")] == ("crashed", "bad things")
    assert st[("demo", "t2")][0] == "crashed" and "invalid result" in st[("demo", "t2")][1]
    assert st[("demo", "t3")][0] == "error"
    assert st[("demo", "t4")][0] == "ok"


def test_slow_task_times_out(world):
    store, fns, runner, _ = world

    def slow(event, timeout):
        raise TimeoutError("read timeout")

    fns.add("slow", slow)
    put_manifest(store, "demo", manifest("demo", task("t1", "slow", timeout_seconds=5)))
    runner.run("mac-login")
    assert statuses(store)[("demo", "t1")][0] == "timeout"


def test_runner_gives_up_on_a_task_that_never_returns(world):
    store, fns, _, clock = world

    def hang(event, timeout):
        time.sleep(1.5)
        return ok(event, timeout)

    fns.add("hang", hang, tasks="t1")
    fns.add("good", ok, tasks="t2")
    put_manifest(store, "demo", manifest("demo", task("t1", "hang", timeout_seconds=5), task("t2", "good")))
    impatient = Runner(Settings("registry", "results"), store, fns, now=lambda: clock["now"], grace=-4.7)  # waits 0.3 s
    start = time.monotonic()
    impatient.run("mac-login")
    assert time.monotonic() - start < 1.2
    st = statuses(store)
    assert st[("demo", "t1")][0] == "timeout" and st[("demo", "t2")][0] == "ok"


def test_bad_manifest_is_invalid_and_other_apps_run(world):
    store, fns, runner, _ = world
    fns.add("demo-fn", ok)
    put_manifest(store, "demo", manifest("demo", task("t1", "demo-fn")))
    put_manifest(store, "broken", {"standard": "dailytask/1", "app": "wrong-name", "repo": "X", "tasks": []})
    store.objects[("registry", "apps/notjson/dailytask.json")] = "{not json"
    runner.run("mac-login")
    doc = store.get_json("results", "docs2/dailytasks/data/latest.json")
    assert doc["apps"]["demo"] == "ok"
    assert doc["apps"]["broken"].startswith("invalid") and "does not match its folder" in doc["apps"]["broken"]
    assert doc["apps"]["notjson"].startswith("invalid: manifest is not readable JSON")
    assert doc["counts"] == {"ok": 1}


def test_disabled_and_not_due_tasks_are_skipped(world):
    store, fns, runner, clock = world
    fns.add("demo-fn", ok, tasks="t1 t2 t3")
    weekdays = {**task("t3", "demo-fn"), "when": {"on": ["mac-login"], "weekdays_only": True}}
    put_manifest(store, "demo", manifest("demo", task("t1", "demo-fn", enabled=False), task("t2", "demo-fn", on=("daily",)), weekdays))
    clock["now"] = datetime(2026, 12, 27, 14, 0, tzinfo=UTC)  # Sunday in St. Louis
    runner.run("mac-login")
    st = statuses(store, day="2026-12-27")
    assert st[("demo", "t1")] == ("skipped", "disabled")
    assert st[("demo", "t2")] == ("skipped", "not set to run on mac-login")
    assert st[("demo", "t3")] == ("skipped", "weekdays only")
    assert fns.calls == []


def test_previous_result_is_passed_to_the_task(world):
    store, fns, runner, clock = world
    fns.add("demo-fn", ok)
    put_manifest(store, "demo", manifest("demo", task("t1", "demo-fn")))
    runner.run("mac-login")
    clock["now"] = datetime(2026, 12, 29, 14, 0, tzinfo=UTC)
    runner.run("mac-login")
    assert fns.calls[0][1]["previous"] is None and fns.calls[1][1]["previous"]["summary"] == "done t1"


def test_old_runs_are_pruned_by_keep_days(world):
    store, fns, runner, clock = world
    fns.add("demo-fn", ok)
    put_manifest(store, "demo", manifest("demo", task("t1", "demo-fn", keep_days=2)))
    for d in (24, 25, 26, 27, 28):
        clock["now"] = datetime(2026, 12, d, 14, 0, tzinfo=UTC)
        runner.run("mac-login")
    index = store.get_json("results", "docs2/dailytasks/data/index.json")
    assert index["keep_days"] == 30  # the default keep is the floor; longer keep_days raise it
    assert [r["day"] for r in index["runs"]][0] == "2026-12-28"


def test_runner_sends_suite_events_for_warnings_and_the_run(world):
    store, fns, _, clock = world

    def warn(event, timeout):
        return {"standard": "dailytask/1", "status": "warn", "summary": "work2 at 85% of budget"}

    fns.add("w", warn, tasks="t1")
    fns.add("g", ok, tasks="t2")
    put_manifest(store, "demo", manifest("demo", task("t1", "w"), task("t2", "g")))
    sent = []
    Runner(Settings("registry", "results"), store, fns, now=lambda: clock["now"], events=sent.extend).run("mac-login")
    types = [e["type"] for e in sent]
    assert types == ["dailytask.run.finished", "dailytask.task.warn"]
    w = sent[1]
    assert w["data"]["title"] == "Task t1" and w["data"]["summary"] == "work2 at 85% of budget" and w["spec"] == "daily-event/1"


def test_a_failing_bus_does_not_fail_the_run(world):
    store, fns, _, clock = world
    fns.add("demo-fn", ok)
    put_manifest(store, "demo", manifest("demo", task("t1", "demo-fn")))

    def broken(events):
        raise RuntimeError("bus down")

    out = Runner(Settings("registry", "results"), store, fns, now=lambda: clock["now"], events=broken).run("mac-login")
    assert out["counts"] == {"ok": 1}


def test_unknown_trigger_is_refused(world):
    _, _, runner, _ = world
    with pytest.raises(ValueError):
        runner.run("whenever")
