#!/usr/bin/env python3
"""Install, test or remove the Mac hook (a LaunchAgent that runs scripts/morning.py at login and at 07:45).
  python3 scripts/install-mac-hook.py            install and load it
  python3 scripts/install-mac-hook.py --test     install, then run it once now
  python3 scripts/install-mac-hook.py --remove   unload and delete it
"""

from __future__ import annotations

import os
import plistlib
import subprocess  # noqa: S404 (fixed argv: launchctl and our own script)
import sys
from pathlib import Path

LABEL = "com.ffj.dailytasks"
ROOT = Path(__file__).resolve().parents[1]
PLIST = Path.home() / "Library" / "LaunchAgents" / f"{LABEL}.plist"
LOG = Path.home() / "Library" / "Logs" / "dailytasks.log"


def python() -> str:
    for p in ("/opt/homebrew/bin/python3.12", "/opt/homebrew/bin/python3", "/usr/local/bin/python3"):
        if Path(p).exists():
            return p
    return sys.executable


def launchctl(*args: str) -> int:
    return subprocess.run(["/bin/launchctl", *args], check=False, capture_output=True).returncode  # noqa: S603


def main(argv: list[str]) -> int:
    domain = f"gui/{os.getuid()}"
    launchctl("bootout", domain, str(PLIST))  # ignore "not loaded"
    if "--remove" in argv:
        PLIST.unlink(missing_ok=True)
        print("Removed the DailyTasks Mac hook.")
        return 0
    PLIST.parent.mkdir(parents=True, exist_ok=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    PLIST.write_bytes(plistlib.dumps({
        "Label": LABEL,
        "ProgramArguments": [python(), str(ROOT / "scripts" / "morning.py")],
        "RunAtLoad": True,
        "StartCalendarInterval": {"Hour": 7, "Minute": 45},
        "StandardOutPath": str(LOG),
        "StandardErrorPath": str(LOG),
        "ProcessType": "Background",
    }))
    if launchctl("bootstrap", domain, str(PLIST)):
        print(f"Wrote {PLIST} but launchctl could not load it. Try: launchctl bootstrap {domain} {PLIST}", file=sys.stderr)
        return 1
    print(f"Installed {PLIST}: runs at login and at 07:45. Log: {LOG}")
    if "--test" in argv:
        return subprocess.run([python(), str(ROOT / "scripts" / "morning.py"), "--force"], check=False).returncode  # noqa: S603
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
