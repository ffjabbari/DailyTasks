#!/usr/bin/env python3
"""The Mac hook's script (Docs/005-mac-hook.html): run today's daily tasks, notify, open the Daily Tasks tab.

Started by the LaunchAgent at login and at 07:45. Standard library only. Uses the AWS CLI with the invoke-only profile
dailytasks-invoke; the dead AWS keys a shell profile may export are removed so the profile is used.
  python3 scripts/morning.py            once a day (does nothing if today already ran)
  python3 scripts/morning.py --force    run now even if today already ran (the runner still returns today's run)
  python3 scripts/morning.py --no-open  don't open the browser
Optional iMessage to Fred's iPhone: put {"imessage_to": "+1..."} in ~/.dailytasks/config.json (kept off the repo). It is sent through the
Messages app on this Mac, from Fred's own Apple ID.
"""

from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess  # noqa: S404 (fixed argv: the AWS CLI, osascript, open)
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

PROFILE = "dailytasks-invoke"
FUNCTION = "dailytasks-runner"
TAB_URL = "https://ffjconsultingllc.com/docs2/dailytasks/"
LOCAL_PAGE = Path.home() / ".dailytasks" / "today.html"
STATE = Path.home() / ".dailytasks"
LOG = Path.home() / "Library" / "Logs" / "dailytasks.log"
PATHS = ["/opt/homebrew/bin", "/usr/local/bin", "/usr/bin", "/bin"]


def log(line: str) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {line}\n")


def notify(title: str, text: str) -> None:
    script = f"display notification {json.dumps(text)} with title {json.dumps(title)}"
    subprocess.run(["/usr/bin/osascript", "-e", script], check=False, capture_output=True)  # noqa: S603


def imessage(text: str) -> None:
    cfg = STATE / "config.json"
    try:
        to = json.loads(cfg.read_text()).get("imessage_to", "") if cfg.exists() else ""
    except ValueError:
        log("config.json is not valid JSON; no iMessage sent")
        return
    if not to:
        return
    script = ('on run argv\n with timeout of 90 seconds\n tell application "Messages"\n set svc to 1st account whose service type = iMessage\n'
              ' send (item 1 of argv) to participant (item 2 of argv) of svc\n end tell\n end timeout\nend run')
    # Right after login Messages may not be running yet (Dec 28: "AppleEvent timed out"): start it in the background, then retry.
    subprocess.run(["/usr/bin/open", "-g", "-a", "Messages"], check=False, capture_output=True)  # noqa: S603
    for attempt in range(1, 4):
        time.sleep(10 if attempt == 1 else 30)
        r = subprocess.run(["/usr/bin/osascript", "-e", script, text, to], check=False, capture_output=True, text=True)  # noqa: S603
        if r.returncode == 0:
            log(f"imessage sent (attempt {attempt})")
            return
        log(f"imessage attempt {attempt} failed: {r.stderr.strip()[:200]}")
    notify("DailyTasks", "Could not send the iMessage; see the log")


def task_lines(run: dict | None) -> list[str]:
    """One line per task that ran: its title and its own summary, for the iMessage and the local page."""
    out = []
    for t in (run or {}).get("tasks", []):
        if t.get("status") == "skipped":
            continue
        text = (t.get("result") or {}).get("summary") or t.get("reason") or t.get("status")
        out.append(f"{t.get('title', t.get('task'))}: {text}")
    return out


def esc(s: object) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def write_local_page(run: dict | None, summary: str) -> Path:
    """Today's run as a page on this Mac, so Fred sees it without signing in to the website."""
    rows = ""
    for t in (run or {}).get("tasks", []):
        r = t.get("result") or {}
        table = ""
        data = r.get("data") or {}
        if r.get("widget") == "table" and data.get("columns"):
            head = "".join(f"<th>{esc(c)}</th>" for c in data["columns"])
            body = "".join("<tr>" + "".join(f"<td>{esc('' if c is None else c)}</td>" for c in row) + "</tr>" for row in data.get("rows", [])[:50])
            table = f"<table><tr>{head}</tr>{body}</table>"
        notes = "".join(f"<p class='n'>{esc(n)}</p>" for n in r.get("notes", []))
        rows += (f"<div class='t s-{esc(t.get('status'))}'><div class='h'><span>{esc(t.get('status'))}</span><b>{esc(t.get('title', t.get('task')))}</b></div>"
                 f"<p>{esc(r.get('summary') or t.get('reason') or '')}</p>{table}{notes}<div class='m'>{esc(t.get('app'))} · {esc(t.get('task'))}</div></div>")
    when = datetime.now().strftime("%A %b %d, %I:%M %p")
    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Daily Tasks · today</title><style>
body{{margin:0;font-family:'Segoe UI',Roboto,Helvetica,Arial,sans-serif;background:#f4f7fb;color:#1e293b}}
header{{background:linear-gradient(135deg,#0c2340,#0f3460);color:#fff;padding:22px 24px}}header h1{{margin:0 0 6px;font-size:24px}}
header p{{margin:0;color:#dbe6f3}}header a{{color:#fbbf24}}main{{max-width:1100px;margin:0 auto;padding:18px}}
.t{{background:#fff;border:1px solid #e2e8f0;border-top:5px solid #64748b;border-radius:10px;padding:14px 16px;margin-bottom:14px}}
.s-ok{{border-top-color:#15803d}}.s-warn{{border-top-color:#e8a020}}.s-error,.s-crashed,.s-timeout{{border-top-color:#b91c1c}}
.h{{display:flex;gap:10px;align-items:center}}.h span{{font-size:11px;text-transform:uppercase;background:#e8eef7;border-radius:999px;padding:2px 8px}}
table{{border-collapse:collapse;width:100%;font-size:13px;margin-top:6px}}th{{text-align:left;background:#e8eef7;padding:6px 8px}}td{{border-top:1px solid #e2e8f0;padding:6px 8px}}
.n,.m{{color:#64748b;font-size:12px}}</style></head><body>
<header><h1>Daily Tasks</h1><p>{esc(summary)} · {esc(when)} · on this Mac, no sign-in ·
<a href="{TAB_URL}">full dashboard on the website</a></p></header><main>{rows or "<p>No tasks ran.</p>"}</main></body></html>"""
    LOCAL_PAGE.parent.mkdir(exist_ok=True)
    LOCAL_PAGE.write_text(html)
    LOCAL_PAGE.chmod(0o600)
    return LOCAL_PAGE


def wait_for_network(seconds: int = 120) -> bool:
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        try:
            socket.create_connection(("lambda.us-east-1.amazonaws.com", 443), timeout=5).close()
            return True
        except OSError:
            time.sleep(5)
    return False


def invoke(trigger: str) -> dict:
    aws = shutil.which("aws", path=os.pathsep.join(PATHS))
    if not aws:
        raise RuntimeError("AWS CLI not found")
    env = {k: v for k, v in os.environ.items() if k not in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN", "AWS_PROFILE")}
    env["PATH"] = os.pathsep.join(PATHS)
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "out.json"
        r = subprocess.run([aws, "--profile", PROFILE, "--region", "us-east-1", "lambda", "invoke", "--function-name", FUNCTION,  # noqa: S603
                            "--cli-binary-format", "raw-in-base64-out", "--payload", json.dumps({"trigger": trigger}),
                            "--cli-read-timeout", "900", str(out)], capture_output=True, text=True, env=env, check=False)
        if r.returncode:
            raise RuntimeError((r.stderr or r.stdout).strip().splitlines()[-1][:200] if (r.stderr or r.stdout).strip() else "aws lambda invoke failed")
        meta = json.loads(r.stdout or "{}")
        body = json.loads(out.read_text() or "{}")
        if meta.get("FunctionError"):
            raise RuntimeError(f"runner failed: {str(body.get('errorMessage', body))[:200]}")
        return body


def main(argv: list[str]) -> int:
    today = datetime.now().strftime("%Y-%m-%d")
    marker = STATE / "last-run"
    if "--force" not in argv and marker.exists() and marker.read_text().strip() == today:
        return 0
    if not wait_for_network():
        log("no network after 2 minutes; will try again at the next login or 07:45")
        return 1
    try:
        out = invoke("mac-login")
    except Exception as exc:  # noqa: BLE001 - tell Fred, never crash silently
        log(f"failed: {exc}")
        notify("DailyTasks", f"Could not run: {exc}"[:200])
        return 1
    summary = out.get("summary", "done")
    STATE.mkdir(exist_ok=True)
    marker.write_text(today)
    log(f"ok: {summary}")
    lines = task_lines(out.get("run"))
    notify("DailyTasks", lines[0] if lines else summary)
    imessage("\n".join([summary, *lines, TAB_URL]))
    page = write_local_page(out.get("run"), summary)
    if "--no-open" not in argv:
        chrome = Path("/Applications/Google Chrome.app")
        target = str(page)  # the page on this Mac: no sign-in needed; it links to the website dashboard
        cmd = ["/usr/bin/open", "-a", str(chrome), target] if chrome.exists() else ["/usr/bin/open", target]  # Chrome, else the default browser
        subprocess.run(cmd, check=False)  # noqa: S603
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
