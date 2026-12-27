#!/usr/bin/env python3
"""Create the access key for the invoke-only IAM user dailytasks-invoke and save it as the AWS CLI profile dailytasks-invoke.

The secret goes straight into ~/.aws/credentials and is never printed; only the last 4 characters of the key ID are shown.
Run once, after the dailytasks stack is applied. It uses the admin profile only to create the key.
  python3 scripts/create-hook-key.py
"""

from __future__ import annotations

import configparser
import json
import os
import subprocess  # noqa: S404 (fixed argv: the AWS CLI)
import sys
from pathlib import Path

USER, PROFILE, ADMIN = "dailytasks-invoke", "dailytasks-invoke", "website-deploy"
CREDS = Path.home() / ".aws" / "credentials"


def aws(*args: str) -> dict:
    env = {k: v for k, v in os.environ.items() if k not in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN")}
    r = subprocess.run(["aws", "--profile", ADMIN, "--output", "json", *args], capture_output=True, text=True, env=env, check=False)  # noqa: S603, S607
    if r.returncode:
        raise SystemExit(f"aws {' '.join(args[:2])} failed: {r.stderr.strip()[:300]}")
    return json.loads(r.stdout or "{}")


def main() -> int:
    cfg = configparser.RawConfigParser()
    cfg.read(CREDS)
    if cfg.has_section(PROFILE):
        print(f"Profile {PROFILE} already exists in {CREDS}; nothing to do.")
        return 0
    existing = aws("iam", "list-access-keys", "--user-name", USER)["AccessKeyMetadata"]
    if existing:
        print(f"{USER} already has a key ending {existing[0]['AccessKeyId'][-4:]} but no local profile. Delete that key first.", file=sys.stderr)
        return 1
    key = aws("iam", "create-access-key", "--user-name", USER)["AccessKey"]
    CREDS.parent.mkdir(mode=0o700, exist_ok=True)
    text = CREDS.read_text() if CREDS.exists() else ""  # the existing file is left as it is; one section is appended
    with CREDS.open("a") as f:
        f.write(("" if text.endswith("\n") or not text else "\n")
                + f"\n[{PROFILE}]\naws_access_key_id = {key['AccessKeyId']}\naws_secret_access_key = {key['SecretAccessKey']}\n")
    CREDS.chmod(0o600)
    print(f"Saved profile {PROFILE} (key ending {key['AccessKeyId'][-4:]}) in {CREDS}. It may only invoke dailytasks-runner.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
