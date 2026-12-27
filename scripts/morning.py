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
    script = ('on run argv\n tell application "Messages"\n set svc to 1st account whose service type = iMessage\n'
              ' send (item 1 of argv) to participant (item 2 of argv) of svc\n end tell\nend run')
    r = subprocess.run(["/usr/bin/osascript", "-e", script, text, to], check=False, capture_output=True, text=True)  # noqa: S603
    log("imessage sent" if r.returncode == 0 else f"imessage failed: {r.stderr.strip()[:200]}")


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
    notify("DailyTasks", summary)
    imessage(f"{summary}\n{TAB_URL}")
    if "--no-open" not in argv:
        chrome = Path("/Applications/Google Chrome.app")
        cmd = ["/usr/bin/open", "-a", str(chrome), TAB_URL] if chrome.exists() else ["/usr/bin/open", TAB_URL]  # Chrome, else the default browser
        subprocess.run(cmd, check=False)  # noqa: S603
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
