#!/usr/bin/env python3
"""Build the PUBLIC Daily suite pages (public-suite/) for ffjconsultingllc.com/daily/, from the Docs of the five Daily repos, and check them.

  python3 scripts/build_public_suite.py            build and check (nothing uploaded)
  python3 scripts/build_public_suite.py --push     build, check, upload to the website under daily/, refresh the CDN cache

What changes in the public copy (the repos stay as they are):
  - personal details are replaced: the client's name, the SBA demo, real cost figures, private paths, the private repo link;
  - each app gets a "Daily suite" back link, and a landing page lists the five apps.
Then a checker fails the build if anything private is left (the same rules as the Education and LendingEngine public sites, plus
names and figures from this suite). Nothing is uploaded if the check fails.
Settings for --push come from publish-public.env (git-ignored): AWS_PROFILE, SITE_BUCKET, CLOUDFRONT_DISTRIBUTION_ID.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess  # noqa: S404 (fixed argv: the AWS CLI)
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPOS = ROOT.parent
OUT = ROOT / "public-suite"
PREFIX = "daily"

APPS = [  # (repo, folder, icon, one line)
    ("DailyTasks", "tasks", "⏰", "One runner for every app's daily work: each app lists its daily tasks, the runner invokes them, and the results appear on one morning dashboard."),
    ("DailyNotes", "notes", "📝", "Notes you can talk to: capture by voice, auto-filing, to-dos from meetings and documents, and answers from your notes with citations."),
    ("DailyDocuments", "documents", "📄", "A writing partner on top of Google Docs: drafts from your own notes and meetings, proposed edits, fact checks, agendas and minutes."),
    ("DailyCalendar", "calendar", "📅", "A calendar that schedules for you, on top of Google Calendar and Outlook: one view across vendors, booking by conversation, briefings."),
    ("DailyMeetings", "meetings", "🎥", "An agent around the calls you already have in Meet, Teams or Zoom: minutes, decisions, action items and follow-ups."),
    ("DailyAdvertising", "advertising", "📣", "Advertising for classes, jobs and an Agentic AI portfolio: drafts of posts, flyers and job ads, each approved before it goes out, with every answer traced to its ad."),
    ("DailyClasses", "classes", "🎓", "Community classes in computers and AI, new immigrants first: sign-ups by QR code, lessons in the student's language, attendance, certificates."),
    ("DailyWork", "work", "🧰", "Work for graduates of the classes, at rental homes and with other employers: jobs, matching, work orders on a phone, follow-ups."),
]
PRIVATE_CARDS = {"DailyWork": {"005-hiring-rules.html"}}  # published only to the private copy

REPLACE = [  # (pattern, replacement): personal details out of the public copy
    (r"work\.interview\.scheduled", "work.call.scheduled"),
    (r"An interview or client call for Fred", "A client call for Fred"),
    (r"\binterviews, applications and client calls\b", "applications and client calls"),
    (r"\bClient calls and interviews\b", "Client calls"), (r"\bclient calls and interviews\b", "client calls"),
    (r"\binterviews and client calls\b", "client calls"), (r"\bApplications, interviews and client calls\b", "Applications and client calls"),
    (r"\binterviews on DailyCalendar\b", "calls on DailyCalendar"), (r"\binterview practice with AI\b", "practice with AI"),
    (r"\binterviews, ClientRequest sessions\b", "client calls, ClientRequest sessions"), (r"\binterviews, and talks\b", "client calls and talks"),
    (r"\binterviews\b", "client calls"), (r"\bInterviews\b", "Client calls"), (r"\binterview\b", "client call"),
    (r"\brecruiters, interviews\b", "hiring managers, client calls"), (r"\bRecruiters and clients\b", "Hiring managers and clients"),
    (r"\bRecruiters, hiring managers, clients\b", "Hiring managers and clients"), (r"\brecruiter messages\b", "messages from hiring managers"),
    (r"\brecruiters\b", "hiring managers"), (r"\bRecruiters\b", "Hiring managers"),
    (r"\bjob descriptions\b", "job posts"),
    (r"git::ssh://git@github\.com/ffjabbari/DailyTasks\.git//terraform/modules/dailytaskable\?ref=v1\.0\.[01]", "../modules/dailytaskable"),
    (r"https://ffjconsultingllc\.com/docs2/dailytasks/", "https://(private dashboard)/"),
    (r"/docs2/dailytasks/data/", "/(private area)/dailytasks/data/"),
    (r"docs2/dailytasks/data/", "(private area)/dailytasks/data/"),
    (r"/docs2/dailytasks/", "/(private area)/dailytasks/"),
    (r"docs2/dailytasks", "(private area)/dailytasks"),
    (r"sync-docs2\.sh", "the private area's sync script"),
    (r"/docs2\*", "/(private area)*"),
    (r"/docs2/", "/(private area)/"),
    (r"/docs2\b", "/(private area)"),
    (r"\bDocs2\b", "the private area"),
    (r"\bSBA demo\b", "product demo"),
    (r"\bSBA form\b", "tax form"),
    (r"\bSBA Lending\b", "a client project"),
    (r"\blabeled SBA\b", "labeled Project"),
    (r"\bSBA\b", "Project"),
    (r"\bBill's\b", "Alex's"),
    (r"\bBill\b", "Alex"),
    (r"\$17\.6[0-9]|\$17\.70", "$12.40"), (r"\b17\.6[0-9]\b|\b17\.7\b", "12.4"),
    (r"\$35\.47", "$24.80"), (r"\b35\.47\b", "24.8"),
    (r"\$21\.11", "$24.80"), (r"\b21\.11\b", "24.8"),
    (r"\$0\.76", "$0.90"), (r"\b0\.76\b", "0.9"),
    (r"\$1\.02", "$0.90"), (r"\$2\.59", "$1.30"), (r"\b2\.59\b", "1.3"), (r"\$1\.21", "$1.30"), (r"\b1\.21\b", "1.3"),
]

FORBIDDEN = [  # (pattern, why it must not be public)
    (r"(?i)\binterview|\bworksheet|\brecruiter|\bjob (spec|description)|ameren|charter communications", "interview or employer material"),
    (r"\b\d{12}\b", "possible AWS account id"),
    (r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}", "email address"),
    (r"(?i)ffj-docs2|docs2|us-east-1_[A-Za-z0-9]{6,}|E3545N3N8YO2FZ|arn:aws:iam::\d|execute-api|amazoncognito|\.auth\.", "private infrastructure identifier"),
    (r"(?i)github\.com/ffjabbari|ffjabbari", "link to or name of the private repository"),
    (r"127\.0\.0\.1|localhost|file://|/Users/", "local-only path or link"),
    (r"AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}", "AWS access key"),
    (r"\bBill\b|\bSBA\b|314[- ]?370|\+1314|17\.70|17\.66|35\.47|21\.11", "personal detail"),
    (r"@@MORE@@", "unfinished placeholder"),
]

LANDING = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>The Daily suite · FFJ Consulting</title>
<meta name="description" content="The Daily suite: agentic, event-driven apps on top of Google and Microsoft: tasks, notes, documents, calendar and meetings.">
<link rel="stylesheet" href="tasks/cards.css">
</head>
<body>
<nav class="topnav"><a class="back" href="/">← FFJ Consulting</a><span class="title">The Daily suite</span><span class="tag">Research and design</span></nav>
<div class="hero">
  <div class="label">Agentic · event-driven · on top of Google and Microsoft</div>
  <h1>The Daily suite</h1>
  <p>Keep using Google Calendar, Docs, Meet and Outlook. The Daily apps put an event-driven wrapper around them and add what they are
  missing for one person: one agent across vendors, by voice or text, answers with citations, and one morning view of everything.</p>
</div>
<div class="wrap">
  <div class="info-box">
    <h3>Where this stands</h3>
    <p><b>Built and running:</b> DailyTasks, the runner and its morning dashboard, with the first daily task (AWS costs) and a Mac hook.
    <b>Designed:</b> DailyNotes, DailyDocuments, DailyCalendar and DailyMeetings: the idea and architecture, use cases with what to wrap and
    what to own, integration use cases as events, connectors to Google and Microsoft, and how they compare.
    <b>Designed, as one pipeline:</b> DailyAdvertising brings people in, DailyClasses teaches them, DailyWork places them in work. By Fred Jabbari, FFJ Consulting LLC.</p>
  </div>
  <div class="cards-grid">
{tiles}  </div>
  <footer class="site">The Daily suite · FFJ Consulting LLC · working ideas, subject to change.</footer>
</div>
</body>
</html>
"""


def scrub(text: str) -> str:
    for pat, rep in REPLACE:
        text = re.sub(pat, rep, text)
    return text


def check(out: Path) -> list[str]:
    problems = []
    for f in sorted(out.rglob("*.html")):
        text = re.sub(r"<script[^>]*>.*?</script>", "", f.read_text(), flags=re.S)
        for pat, why in FORBIDDEN:
            for m in re.finditer(pat, text):
                problems.append(f"{f.relative_to(out)}: {why}: {m.group(0)!r}")
        for link in re.findall(r'href="([^"#:]+\.html)', text):
            if not link.startswith("/") and not (f.parent / link).exists():
                problems.append(f"{f.relative_to(out)}: broken link {link}")
    return problems


def build() -> int:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    tiles = ""
    for i, (repo, folder, icon, line) in enumerate(APPS, start=1):
        src, dst = REPOS / repo / "Docs", OUT / folder
        dst.mkdir()
        for f in src.iterdir():
            if f.suffix in (".css", ".js"):
                shutil.copy(f, dst / f.name)
            elif f.suffix == ".html" and not f.name.startswith("000-") and f.name not in PRIVATE_CARDS.get(repo, ()):
                text = scrub(f.read_text())
                for hidden in PRIVATE_CARDS.get(repo, ()):  # the private card's tile and mentions stay out of the public index
                    text = re.sub(r'\s*<div class="card" onclick="window.location.href=\'' + re.escape(hidden) + r'\'">.*?</div>\s*</div>', "", text, flags=re.S)
                    text = re.sub(r", 005 the hiring rules \(private\)", "", text)
                if f.name == "index.html":
                    text = text.replace('<nav class="topnav"><span class="title">', '<nav class="topnav"><a class="back" href="../index.html">← Daily suite</a><span class="title">', 1)
                (dst / f.name).write_text(text)
        n = len([x for x in dst.glob("[0-9][0-9][0-9]-*.html")])
        status = "Built and running" if repo == "DailyTasks" else "Designed"
        tiles += f"""    <div class="card" onclick="window.location.href='{folder}/index.html'">
      <div class="card-number">{i:02d}</div>
      <div class="card-icon">{icon}</div>
      <span class="card-tag">{status}</span>
      <h2>{repo}</h2>
      <p>{line} {n} cards.</p>
      <div class="card-footer"><span class="status">Ready</span><a class="card-link" href="{folder}/index.html">Open →</a></div>
    </div>
"""
    (OUT / "index.html").write_text(LANDING.format(tiles=tiles))
    problems = check(OUT)
    for p in problems:
        print("PUBLIC CHECK FAILED:", p)
    pages = len(list(OUT.rglob("*.html")))
    print(f"public suite: {pages} pages in {OUT.relative_to(ROOT)}/; " + ("check passed" if not problems else f"{len(problems)} problem(s)"))
    return 1 if problems else 0


def push() -> int:
    env_file = ROOT / "publish-public.env"
    env = {}
    for line in env_file.read_text().splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    child = {k: v for k, v in os.environ.items() if k not in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN")}
    p = ["--profile", env["AWS_PROFILE"], "--region", "us-east-1"]
    for cmd in (["aws", *p, "s3", "sync", str(OUT) + "/", f"s3://{env['SITE_BUCKET']}/{PREFIX}/", "--delete", "--exclude", ".DS_Store"],
                ["aws", *p, "cloudfront", "create-invalidation", "--distribution-id", env["CLOUDFRONT_DISTRIBUTION_ID"],
                 "--paths", f"/{PREFIX}/*", f"/{PREFIX}", "--query", "Invalidation.Id", "--output", "text"]):
        if subprocess.run(cmd, env=child, check=False).returncode:  # noqa: S603
            print("failed:", " ".join(cmd[:4]), file=sys.stderr)
            return 1
    print(f"Published to https://ffjconsultingllc.com/{PREFIX}/ (allow a few minutes).")
    return 0


if __name__ == "__main__":
    rc = build()
    if rc == 0 and "--push" in sys.argv:
        rc = push()
    sys.exit(rc)
