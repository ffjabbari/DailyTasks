#!/usr/bin/env python3
"""Build the Daily Tasks tab (dashboard/) and upload it to the website's private area, under docs2/dailytasks/.
  python3 scripts/publish-tab.py            build only
  python3 scripts/publish-tab.py --push     build, upload (keeps data/ untouched), refresh the CDN cache for the tab
Settings come from publish.env (git-ignored): AWS_PROFILE, DOCS_BUCKET, DOCS_PREFIX, CLOUDFRONT_DISTRIBUTION_ID.
The website's sync-docs2.sh must exclude dailytasks/* so its --delete keeps the tab and its data.
"""

from __future__ import annotations

import os
import subprocess  # noqa: S404 (fixed argv: npm and the AWS CLI)
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DASH = ROOT / "dashboard"
REQUIRED = ("AWS_PROFILE", "DOCS_BUCKET", "DOCS_PREFIX", "CLOUDFRONT_DISTRIBUTION_ID")


def load_env(path: Path) -> dict[str, str]:
    env = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    missing = [k for k in REQUIRED if not env.get(k)]
    if missing:
        raise SystemExit(f"publish.env is missing: {', '.join(missing)}")
    if env["DOCS_PREFIX"].strip("/") != "docs2/dailytasks":
        raise SystemExit("DOCS_PREFIX must be docs2/dailytasks")
    return env


def run(cmd: list[str], **kw) -> None:
    if subprocess.run(cmd, check=False, **kw).returncode:  # noqa: S603
        raise SystemExit(f"failed: {' '.join(cmd[:4])} ...")


def main(argv: list[str]) -> int:
    if not (DASH / "node_modules").exists():
        run(["npm", "install", "--no-audit", "--no-fund"], cwd=DASH)
    run(["npm", "run", "build"], cwd=DASH)
    if "--push" not in argv:
        print("Built dashboard/dist. Nothing uploaded. Publish with:  python3 scripts/publish-tab.py --push")
        return 0
    env = load_env(ROOT / "publish.env")
    child = {k: v for k, v in os.environ.items() if k not in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN")}
    p = ["--profile", env["AWS_PROFILE"], "--region", "us-east-1"]
    prefix = env["DOCS_PREFIX"].strip("/")
    run(["aws", *p, "s3", "sync", str(DASH / "dist") + "/", f"s3://{env['DOCS_BUCKET']}/{prefix}/", "--delete",
         "--exclude", "data/*", "--exclude", ".DS_Store", "--cache-control", "no-cache"], env=child)
    run(["aws", *p, "cloudfront", "create-invalidation", "--distribution-id", env["CLOUDFRONT_DISTRIBUTION_ID"],
         "--paths", f"/{prefix}/*", "--query", "Invalidation.Id", "--output", "text"], env=child)
    print(f"Published the Daily Tasks tab to /{prefix}/ (allow a few minutes).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
