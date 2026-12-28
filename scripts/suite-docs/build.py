"""Builds Docs/ (index, 001 idea and architecture, 002 use cases, 003 the Daily suite) for the Daily apps from data files."""
import html, importlib.util, pathlib, shutil, sys

HERE = pathlib.Path(__file__).parent
REPOS = pathlib.Path.home() / "REPO_CURSOR"
STYLE = REPOS / "DailyTasks" / "Docs"
DATE = "Dec 27, 2026"
CLS = """    classDef user fill:#ffffff,stroke:#0073cf,stroke-width:2px,color:#0c2340
    classDef core fill:#0c2340,stroke:#e8a020,stroke-width:2px,color:#ffffff
    classDef gov fill:#0f3460,stroke:#0073cf,stroke-width:1.5px,color:#ffffff
    classDef svc fill:#e8eef7,stroke:#0f3460,stroke-width:1.5px,color:#0c2340
    classDef data fill:#fff7e6,stroke:#e8a020,stroke-width:2px,color:#0c2340
    classDef ai fill:#fff7e6,stroke:#e8a020,stroke-width:2px,color:#0c2340
    classDef ext fill:#e8eef7,stroke:#0f3460,stroke-width:1.5px,color:#0c2340"""
PILL = {"Keep": '<span class="pill lean">Keep</span>', "Later": '<span class="pill open">Later</span>', "Decide": '<span class="pill">Decide</span>'}


def modes():
    return load("modes")


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def e(s):  # escape plain text; text marked with a leading '!' is trusted HTML
    return s[1:] if isinstance(s, str) and s.startswith("!") else html.escape(str(s), quote=False)


def mermaid(code):
    return code.replace("<br/>", "&lt;br/&gt;").rstrip() + ("\n" + CLS if code.lstrip().startswith("flowchart") else "")


def table(headers, rows):
    out = '<div class="card flush"><table>\n<tr>' + "".join(f"<th>{e(h)}</th>" for h in headers) + "</tr>\n"
    for r in rows:
        out += "<tr>" + "".join(f"<td>{PILL.get(c, e(c)) if j == len(r) - 1 and c in PILL else e(c)}</td>" if j else f"<td><b>{e(c)}</b></td>" for j, c in enumerate(r)) + "</tr>\n"
    return out + "</table></div>\n"


def ul(items, ordered=False):
    t = "ol" if ordered else "ul"
    return f'<div class="card"><{t}>' + "".join(f"<li>{e(i)}</li>" for i in items) + f"</{t}></div>\n"


def diagram(title, code):
    return f'<div class="diagram"><h4>{e(title)}</h4><div class="mermaid">\n{mermaid(code)}\n</div></div>\n'


def section(sid, title, body):
    return f'<div class="section" id="{sid}"><div class="sh"><h2>{e(title)}</h2></div>\n{body}</div>\n\n'


def page(num, short, title, label, hero, sections):
    toc = "".join(f'<a href="#{sid}">{e(t)}</a>' for sid, t, _ in sections)
    body = "".join(section(sid, t, b) for sid, t, b in sections)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{num} · {e(short)}</title>
<link rel="stylesheet" href="cards.css">
<script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>
</head><body>
<nav class="topnav"><a class="back" href="index.html">← All cards</a><span class="title">{num} · {e(short)}</span></nav>
<div class="hero"><div class="label">Card {num} · {label} · {DATE}</div><h1>{e(title)}</h1>
<p>{e(hero)}</p></div>
<div class="layout"><aside class="toc"><h4>On this page</h4>
{toc}</aside>
<main class="main">
{body}</main></div>
<script src="cards.js"></script>
</body></html>
"""


def card_001(a):
    s = [
        ("one", "The idea in one minute", f'<div class="say"><b>Fred\'s idea</b>{e(a.SAY)}</div>\n' + ul(a.ONE_MINUTE)),
        ("google", f"What {a.GOOGLE} does today", table(["Area", f"What {a.GOOGLE} does"], a.GOOGLE_FEATURES)
         + '<div class="note">From the public product. Everything here is in version 1\'s scope to match, unless card 002 says Later.</div>\n'),
        ("superset", "What we add: the agentic superset", table(["Capability", "What the agent does"], a.SUPERSET)),
        ("v1", "Version 1: wrap first", ul(modes().V1[a.NAME]) + '<div class="note">Wrap: Google or Microsoft does it and we connect. '
         "Own: we do it. Each feature's mode is a setting (card 003), so a function can move from Wrap to Own later.</div>\n"),
        ("talk", "Voice and text", ul(a.VOICE) + '<div class="note">Every action works by voice or text, through the same agent and the same checks. '
         "Voice uses Amazon Transcribe and Polly; no audio is kept unless the app's purpose is to keep it (card 002 says where).</div>\n"),
        ("agents", "The agents", table(["Agent", "Job", "Acts on its own?"], a.AGENTS)),
        ("arch", "Architecture on AWS", diagram(f"{a.NAME} on AWS (us-east-1, work2)", a.ARCH)
         + table(["Part", "Service", "Why"], a.ARCH_PARTS)),
        ("flow", a.FLOW_TITLE, diagram(a.FLOW_TITLE, a.FLOW)),
        ("data", "What it stores", table(["Thing", "What it holds"], a.DATA)),
        ("daily", "DailyTaskable: its daily tasks", table(["Task", "What the Daily Tasks tile shows", "When"], a.DAILYTASKS)
         + '<div class="note">Each task is a Lambda in this repo, tagged and listed in the DailyTasks registry with the <code>dailytaskable</code> module '
         "(standard <code>dailytask/1</code>). No change to DailyTasks is needed.</div>\n"),
        ("connect", "How it connects to the other Daily apps", table(["App", "Connection"], a.CONNECT) + '<div class="note">Card 003 has the whole suite.</div>\n'),
        ("google-sync", f"Living next to {a.GOOGLE}", ul(a.GOOGLE_SYNC)),
        ("decide", "Decisions to make", '<div class="card flush"><table>\n<tr><th>Question</th><th>Options</th><th>My lean, for discussion</th></tr>\n'
         + "".join(f"<tr><td><b>{e(q)}</b></td><td>{e(o)}</td><td>{e(l)}</td></tr>\n" for q, o, l in a.DECIDE) + "</table></div>\n"),
        ("next", "Next steps", ul(a.NEXT, ordered=True)),
    ]
    return page("001", "The idea and architecture", a.TITLE, "Idea", a.HERO, s)


def card_002(a):
    groups = []
    for gid, gtitle, rows in a.USE_CASES:
        M = modes().MODE
        rows = [(*r[:4], M.get(r[0], ""), r[4]) for r in rows]
        groups.append((gid, gtitle, table(["ID", "Use case", "What happens", "Google has it?", "Mode", "Version 1"], rows)))
    keep = sum(1 for _, _, rows in a.USE_CASES for r in rows if r[-1] == "Keep")
    total = sum(len(rows) for _, _, rows in a.USE_CASES)
    head = [("how", "How to read this", ul([
        "Google has it? says whether " + a.GOOGLE + " does this today (Yes, Partly or No). No means it is part of the agentic superset.",
        "Version 1 is my proposal for what to build first: Keep, Later, or Decide (Fred chooses).",
        "!Mode: <b>Wrap</b> (Google or Microsoft does it; we connect), <b>Own</b> (we do it), <b>Both</b> (theirs with ours on top). It is a setting and can change later.",
        f"Proposed now: {keep} of {total} use cases kept for version 1.",
        "IDs are stable so requirements and tests can trace to them.",
    ]))]
    seq = [("seq", a.SEQ_TITLE, diagram(a.SEQ_TITLE, a.SEQ))]
    return page("002", "Use cases", f"{a.NAME}: use cases", "Design", f"Everything {a.NAME} should do, what {a.GOOGLE} already does, and a proposal for what version 1 keeps.",
                head + groups + seq)


def card_003(s):
    secs = [
        ("why", "Why one suite", ul(s.WHY)),
        ("map", "The suite", diagram("The Daily apps and what they share", s.MAP)),
        ("shared", "Shared foundations", table(["Foundation", "How", "Why"], s.SHARED)),
        ("events", "Events between apps", table(["Event", "Sent by", "Used by"], s.EVENTS)),
        ("meeting", "One meeting, across the suite", diagram("A meeting from booking to follow-up", s.MEETING)),
        ("a2a", "Agents talking to agents", ul(s.A2A)),
        ("owner", "Who owns what", table(["Data", "Owned by", "Others may"], s.OWNER)),
        ("rules", "Rules every Daily app follows", ul([modes().WRAP_RULE] + s.RULES, ordered=True)),
        ("config", "Configured, not coded", ul(modes().CONFIG_INTRO) + diagram("Changing what an app does, without a deploy", modes().CONFIG_FLOW)
         + f'<div class="card"><b>Example settings (SSM Parameter Store)</b><pre class="code">{e(modes().CONFIG_TREE)}</pre></div>\n'),
        ("order", "Build order", table(["#", "App", "Why this order"], s.ORDER)),
        ("cost", "Cost", ul(s.COST)),
    ]
    return page("003", "The Daily suite", "The Daily suite: one family of agentic apps", "Design", s.HERO, secs)


def index(a, cards):
    tiles = ""
    for f, n, icon, tag, title, text in cards:
        tiles += f"""    <div class="card" onclick="window.location.href='{f}'">
      <div class="card-number">{n}</div>
      <div class="card-icon">{icon}</div>
      <span class="card-tag">{tag}</span>
      <h2>{n} · {e(title)}</h2>
      <p>{e(text)}</p>
      <div class="card-footer"><span class="status">Ready</span><a class="card-link" href="{f}">Open →</a></div>
    </div>
"""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{a.NAME} · Cards</title>
<link rel="stylesheet" href="cards.css">
</head>
<body>
<nav class="topnav"><span class="title">{a.NAME}</span><span class="tag">Working idea · for discussion</span></nav>
<div class="hero">
  <div class="label">Architecture cards · part of the Daily suite</div>
  <h1>{a.NAME}</h1>
  <p>{e(a.HERO)}</p>
</div>
<div class="wrap">
  <div class="info-box">
    <h3>How to read these cards</h3>
    <p>Card 001 is the idea and the architecture. Card 002 lists the use cases with a proposal for what version 1 keeps. Card 003 is the
    Daily suite: how {a.NAME} connects to DailyTasks, DailyCalendar, DailyNotes, DailyDocuments and DailyMeetings. It is the same in every Daily repo.</p>
  </div>
  <div class="cards-grid">
{tiles}  </div>
  <footer class="site">{a.NAME} · working ideas, subject to change.</footer>
</div>
</body>
</html>
"""


def build(app_module):
    a, s = load(app_module), load("suite")
    docs = REPOS / a.NAME / "Docs"
    docs.mkdir(parents=True, exist_ok=True)
    for f in ("cards.css", "cards.js"):
        shutil.copy(STYLE / f, docs / f)
    (docs / "001-idea.html").write_text(card_001(a))
    (docs / "002-use-cases.html").write_text(card_002(a))
    (docs / "003-daily-suite.html").write_text(card_003(s))
    total = sum(len(rows) for _, _, rows in a.USE_CASES)
    (docs / "index.html").write_text(index(a, [
        ("001-idea.html", "001", a.ICON, "Idea", "The idea and architecture", a.TILE_001),
        ("002-use-cases.html", "002", "🧭", "Design", "Use cases", f"{total} use cases in groups, each marked with whether {a.GOOGLE} has it and a Keep, Later or Decide proposal for version 1."),
        ("003-daily-suite.html", "003", "🔗", "Design", "The Daily suite", "How all the Daily apps connect: one sign-in, events between apps, agents that talk to each other, who owns what, and the build order."),
    ]))
    print(a.NAME, "built:", sorted(p.name for p in docs.iterdir()))


if __name__ == "__main__":
    for m in sys.argv[1:]:
        build(m)
