#!/usr/bin/env python3
"""DailyNotes phone messages on this Mac (DailyNotes Docs/007 FR-N14, card 011). Every 5 minutes, take what DailyNotes queued for the
phone (reminders, new website messages, daily-task warnings, tests) and show each one
as a Mac notification and an iMessage to Fred's iPhone (the same number and Messages app as the morning message).
Uses the invoke-only profile dailytasks-invoke. Standard library only. Reminder emails are sent from AWS as well, so a sleeping Mac
delays only the notification and the iMessage, never the email.
  python3 scripts/reminders.py              pull once now
  python3 scripts/reminders.py --install    install the LaunchAgent (every 5 minutes, and at login)
  python3 scripts/reminders.py --remove     remove it
"""
from __future__ import annotations
import json
import os
import plistlib
import shutil
import subprocess  # noqa: S404 (fixed argv: the AWS CLI, launchctl)
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from morning import PATHS, PROFILE, imessage, log, notify  # noqa: E402
FUNCTION = "dailynotes-reminder"
LABEL = "com.ffj.dailynotes-reminders"
PLIST = Path.home() / "Library" / "LaunchAgents" / f"{LABEL}.plist"


def pull() -> list[dict]:
    aws = shutil.which("aws", path=os.pathsep.join(PATHS))
    if not aws:
        raise RuntimeError("AWS CLI not found")
    env = {k: v for k, v in os.environ.items() if k not in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN", "AWS_PROFILE")}
    env["PATH"] = os.pathsep.join(PATHS)
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "out.json"
        r = subprocess.run([aws, "--profile", PROFILE, "--region", "us-east-1", "lambda", "invoke", "--function-name", FUNCTION,  # noqa: S603
                            "--cli-binary-format", "raw-in-base64-out", "--payload", json.dumps({"action": "pull"}), str(out)],
                           capture_output=True, text=True, env=env, check=False)
        if r.returncode:
            raise RuntimeError((r.stderr or r.stdout).strip()[-200:])
        if json.loads(r.stdout or "{}").get("FunctionError"):
            raise RuntimeError(out.read_text()[:200])
        return json.loads(out.read_text() or "{}").get("reminders", [])


def install(remove: bool) -> int:
    domain = f"gui/{os.getuid()}"
    subprocess.run(["/bin/launchctl", "bootout", domain, str(PLIST)], check=False, capture_output=True)  # noqa: S603
    if remove:
        PLIST.unlink(missing_ok=True)
        print("Removed the reminders LaunchAgent.")
        return 0
    py = next((p for p in ("/opt/homebrew/bin/python3.12", "/opt/homebrew/bin/python3", "/usr/local/bin/python3") if Path(p).exists()), sys.executable)
    logf = str(Path.home() / "Library" / "Logs" / "dailytasks.log")
    PLIST.parent.mkdir(parents=True, exist_ok=True)
    PLIST.write_bytes(plistlib.dumps({"Label": LABEL, "ProgramArguments": [py, str(Path(__file__).resolve())], "RunAtLoad": True,
                                      "StartInterval": 300, "StandardOutPath": logf, "StandardErrorPath": logf, "ProcessType": "Background"}))
    rc = subprocess.run(["/bin/launchctl", "bootstrap", domain, str(PLIST)], check=False, capture_output=True).returncode  # noqa: S603
    print(f"Installed {PLIST}: every 5 minutes. Log: {logf}" if rc == 0 else f"Wrote {PLIST}; launchctl could not load it")
    return rc


def main(argv: list[str]) -> int:
    if "--install" in argv or "--remove" in argv:
        return install("--remove" in argv)
    try:
        due = pull()
    except Exception as exc:  # noqa: BLE001 - offline or asleep: the next run (5 minutes) tries again; the queue keeps them 2 days
        log(f"reminders: pull failed: {str(exc)[:200]}")
        return 0
    for r in due:
        head = r.get("headline") or f"Reminder: {r.get('title', '')}"  # reminders, website messages, daily-task warnings, tests
        notify(head, r.get("text", "") or "Open DailyNotes")
        imessage("\n".join(x for x in (head, r.get("text", ""), r.get("url", "")) if x))
        log(f"phone: delivered {r.get('kind', 'reminders')} {r.get('note_id', '')}".rstrip())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
