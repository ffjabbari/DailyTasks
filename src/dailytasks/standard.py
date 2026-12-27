"""The dailytask/1 standard (Docs/002-standard.html): validation of manifests, events and results.

Plain Python, so the runner Lambda needs no packages beyond what the Lambda runtime has.
Each validator returns a list of problems; an empty list means valid.
"""

from __future__ import annotations

import json
import re
from typing import Any

STANDARD = "dailytask/1"
TRIGGERS = ("mac-login", "daily", "on-demand")
STATUSES_TASK = ("ok", "warn", "error")
STATUSES_RUNNER = ("timeout", "crashed", "invalid", "skipped")
WIDGETS = ("number", "table", "text", "chart")
APP_RE = re.compile(r"^[a-z][a-z0-9-]{1,19}$")
TASK_RE = re.compile(r"^[a-z][a-z0-9-]{1,29}$")
ARN_RE = re.compile(r"^arn:aws:lambda:us-east-1:(\d{12}):function:([A-Za-z0-9_-]{1,64})$")
TIME_RE = re.compile(r"^([01][0-9]|2[0-3]):[0-5][0-9]$")
MAX_RESULT_BYTES = 256 * 1024
TASK_KEYS = {"task", "title", "lambda", "when", "input", "timeout_seconds", "keep_days", "enabled"}
WHEN_KEYS = {"on", "daily_at", "timezone", "weekdays_only"}

TAG_STANDARD, TAG_APP, TAG_TASKS = "dailytask:standard", "dailytask:app", "dailytask:tasks"


def _int_in(v: Any, lo: int, hi: int) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and lo <= v <= hi


def validate_manifest(m: Any, folder_app: str | None = None) -> list[str]:
    """Check a manifest against the schema, plus the rules a schema can't express."""
    if not isinstance(m, dict):
        return ["manifest is not a JSON object"]
    p = []
    extra = set(m) - {"standard", "app", "repo", "tasks"}
    if extra:
        p.append(f"unknown fields: {sorted(extra)}")
    if m.get("standard") != STANDARD:
        p.append(f"standard must be {STANDARD}")
    app = m.get("app")
    if not isinstance(app, str) or not APP_RE.match(app):
        p.append("app must be 2 to 20 lowercase letters, digits or hyphens, starting with a letter")
    elif folder_app is not None and app != folder_app:
        p.append(f"app {app!r} does not match its folder {folder_app!r}")
    if not isinstance(m.get("repo"), str) or not m["repo"] or len(m["repo"]) > 100:
        p.append("repo must be a name of 1 to 100 characters")
    tasks = m.get("tasks")
    if not isinstance(tasks, list) or not 1 <= len(tasks) <= 20:
        p.append("tasks must be a list of 1 to 20 tasks")
        return p
    seen = set()
    for i, t in enumerate(tasks):
        for problem in validate_task(t):
            p.append(f"task {i + 1}: {problem}")
        tid = t.get("task") if isinstance(t, dict) else None
        if tid in seen:
            p.append(f"task {i + 1}: task id {tid!r} is used twice")
        seen.add(tid)
    return p


def validate_task(t: Any) -> list[str]:
    if not isinstance(t, dict):
        return ["not a JSON object"]
    p = []
    extra = set(t) - TASK_KEYS
    if extra:
        p.append(f"unknown fields: {sorted(extra)}")
    if not isinstance(t.get("task"), str) or not TASK_RE.match(t["task"]):
        p.append("task must be 2 to 30 lowercase letters, digits or hyphens, starting with a letter")
    if not isinstance(t.get("title"), str) or not t["title"] or len(t["title"]) > 120:
        p.append("title must be 1 to 120 characters")
    if not isinstance(t.get("lambda"), str) or not ARN_RE.match(t["lambda"]):
        p.append("lambda must be a Lambda function ARN in us-east-1")
    w = t.get("when")
    if not isinstance(w, dict):
        p.append("when is required")
    else:
        if set(w) - WHEN_KEYS:
            p.append(f"when has unknown fields: {sorted(set(w) - WHEN_KEYS)}")
        on = w.get("on")
        if not isinstance(on, list) or not on or any(x not in TRIGGERS for x in on):
            p.append(f"when.on must list one or more of {list(TRIGGERS)}")
        if "daily_at" in w and (not isinstance(w["daily_at"], str) or not TIME_RE.match(w["daily_at"])):
            p.append("when.daily_at must be HH:MM")
        if "weekdays_only" in w and not isinstance(w["weekdays_only"], bool):
            p.append("when.weekdays_only must be true or false")
    if "input" in t and not isinstance(t["input"], dict):
        p.append("input must be an object")
    if "timeout_seconds" in t and not _int_in(t["timeout_seconds"], 5, 840):
        p.append("timeout_seconds must be 5 to 840")
    if "keep_days" in t and not _int_in(t["keep_days"], 1, 400):
        p.append("keep_days must be 1 to 400")
    if "enabled" in t and not isinstance(t["enabled"], bool):
        p.append("enabled must be true or false")
    return p


def validate_result(r: Any) -> list[str]:
    """Check what a task Lambda returned."""
    if not isinstance(r, dict):
        return ["result is not a JSON object"]
    p = []
    if r.get("standard") != STANDARD:
        p.append(f"standard must be {STANDARD}")
    if r.get("status") not in STATUSES_TASK:
        p.append(f"status must be one of {list(STATUSES_TASK)}")
    if not isinstance(r.get("summary"), str) or not r["summary"] or len(r["summary"]) > 200:
        p.append("summary must be 1 to 200 characters")
    if "widget" in r and r["widget"] not in WIDGETS:
        p.append(f"widget must be one of {list(WIDGETS)}")
    links = r.get("links", [])
    if not isinstance(links, list) or any(not isinstance(x, dict) or not str(x.get("url", "")).startswith("https://") or not x.get("title") for x in links):
        p.append("links must be a list of {title, url} with https URLs")
    if len(json.dumps(r, default=str).encode()) > MAX_RESULT_BYTES:
        p.append("result is larger than 256 KB")
    return p


def make_event(run_id: str, app: str, task: dict, trigger: str, deadline: str, previous: dict | None) -> dict:
    return {"standard": STANDARD, "run_id": run_id, "app": app, "task": task["task"], "trigger": trigger,
            "deadline": deadline, "input": task.get("input", {}), "previous": previous}


def check_tags(tags: dict[str, str], app: str, task: str) -> str | None:
    """The reason a Lambda may not be invoked for this task, or None if its tags allow it."""
    if tags.get(TAG_STANDARD) != STANDARD:
        return "lambda not tagged for dailytask/1"
    if tags.get(TAG_APP) != app:
        return f"lambda tagged for app {tags.get(TAG_APP)!r}, not {app!r}"
    if task not in tags.get(TAG_TASKS, "").split():
        return f"lambda not tagged for task {task!r}"
    return None


def is_dailytask_event(event: Any) -> bool:
    """For task Lambdas: true when the DailyTask runner is calling."""
    return isinstance(event, dict) and event.get("standard") == STANDARD
