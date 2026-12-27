"""Adds card 004 (integration use cases) and card 005 (connectors) to each Daily app, and their tiles to the index."""
import importlib.util, pathlib, re, sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import build as B  # noqa: E402

SHORT = {"DailyNotes": "Notes", "DailyDocuments": "Documents", "DailyCalendar": "Calendar", "DailyMeetings": "Meetings"}
PHASE = {"P1": '<span class="pill lean">P1</span>', "P2": '<span class="pill open">P2</span>', "P3": '<span class="pill">P3</span>'}


def rows_table(rows, show_source=True):
    head = ["ID"] + (["From"] if show_source else []) + ["Fred does", "Event", "Creates or changes in", "What", "Outside system", "Phase"]
    out = '<div class="card flush"><table>\n<tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>\n"
    for r in rows:
        iid, src, feat, ev, tgt, what, ext, ph = r
        cells = [f'<b style="white-space:nowrap">{iid}</b>'] + ([B.e(I.APPS[src])] if show_source else []) + [B.e(feat), f"<code>{B.e(ev)}</code>",
                 B.e(", ".join(I.APPS.get(t.strip(), t.strip()) for t in tgt.split(","))), B.e(what), B.e(ext), PHASE.get(ph, ph)]
        out += "<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>\n"
    return out + "</table></div>\n"


def targets(r):
    return [t.strip() for t in r[4].split(",")]


def app_flow(short, name):
    sent = [r for r in I.ROWS if r[1] == short]
    recv = [r for r in I.ROWS if short in targets(r) and r[1] != short]
    lines = ["flowchart LR", f'    ME["{name}"]:::core']
    out_t = sorted({t for r in sent for t in targets(r) if t in I.APPS and t != short})
    in_s = sorted({r[1] for r in recv})
    for t in out_t:
        evs = sorted({r[3].split(" ")[0] for r in sent if t in targets(r)})[:3]
        lines.append(f'    ME -- "{"<br/>".join(evs)}" --> O_{t}["{I.APPS[t]}"]:::svc')
    for s in in_s:
        evs = sorted({r[3].split(" ")[0] for r in recv if r[1] == s})[:3]
        lines.append(f'    I_{s}["{I.APPS[s]}"]:::svc -- "{"<br/>".join(evs)}" --> ME')
    ext = sorted({r[6] for r in sent + recv if r[6] != "None"})
    if any("Google" in x for x in ext):
        lines.append('    G["Google"]:::ext -. "connector" .- ME')
    if any("Microsoft" in x or "OneDrive" in x for x in ext):
        lines.append('    MS["Microsoft"]:::ext -. "connector" .- ME')
    return "\n".join(lines)


def card_004(a):
    short = SHORT[a.NAME]
    sent = [r for r in I.ROWS if r[1] == short]
    recv = [r for r in I.ROWS if short in targets(r) and r[1] != short]
    p1 = sum(1 for r in sent + recv if r[7] == "P1")
    s = [
        ("idea", "The idea", f'<div class="say"><b>Fred\'s rule</b>Every feature of any Daily app is connected to the other apps\' features. '
         "The apps send events to each other, and using one app creates a component in another app when it applies.</div>\n"
         + B.ul([f"{a.NAME} sends {len(sent)} kinds of events and receives {len(recv)}; {p1} of them are in phase 1 (start small, near-zero cost).",
                 "P1 is the first, low-cost version; P2 next; P3 later.", "The full catalog for the whole suite is at the bottom, the same in every Daily repo."])),
        ("map", f"{a.NAME}'s events", B.diagram(f"What {a.NAME} sends and receives", app_flow(short, a.NAME))),
        ("sends", f"Sent by {a.NAME}", rows_table(sent, show_source=False)),
        ("receives", f"Received by {a.NAME}", rows_table(recv) if recv else B.ul(["None yet."])),
        ("envelope", "What an event looks like", f'<div class="card"><pre class="code">{B.e(I.ENVELOPE)}</pre></div>\n'),
        ("rules", "Rules for events", B.ul(I.RULES, ordered=True)),
        ("loops", "No echo loops", B.diagram("A change from Google flows through the suite but never back to Google", I.LOOP)),
        ("all", "The whole suite's integration catalog", rows_table(I.ROWS)),
    ]
    return B.page("004", "Integration use cases", f"{a.NAME}: integration use cases", "Design",
                  f"How {a.NAME} is connected to the other Daily apps and to Google and Microsoft: every connection as an event, what it creates where, and its phase.", s)


def card_005():
    rows = "".join(f"<tr><td><b>{B.e(c[0])}</b></td><td>{B.e(c[1])}</td><td>{B.e(c[2])}</td><td>{B.e(c[3])}</td><td>{B.e(c[4])}</td>"
                   f"<td>{PHASE.get(c[5].split(' ')[0], '')} {B.e(c[5][2:].strip())}</td><td>{B.e(c[6])}</td></tr>\n" for c in I.CONNECTORS)
    s = [
        ("stance", "Not an island", B.ul([
            "The Daily apps extend Google and Microsoft where those are open, and use standards (ICS, CalDAV) everywhere else.",
            "Each Daily app keeps its own copy and a link to the outside item, so nothing is lost if an account is disconnected.",
            "Start small: personal Google and Microsoft accounts, free APIs, nothing that bills while idle.",
        ])),
        ("arch", "How connectors work", B.diagram("One connector per outside system, joined to the suite by events", I.CONNECTOR_ARCH)),
        ("table", "Outside systems, for personal accounts", '<div class="card flush"><table>\n<tr><th>System</th><th>Open for a personal account?</th>'
         "<th>Changes come in by</th><th>We change it with</th><th>Permission asked</th><th>Phase</th><th>Cost</th></tr>\n" + rows + "</table></div>\n"),
        ("p1", "Phase 1: start small, near-zero cost", B.ul(I.PHASE1)),
        ("cant", "What isn't possible (and the way around it)", B.ul(I.NOT_POSSIBLE)),
        ("signin", "Sign-in, tokens and security", B.ul(I.OAUTH)),
    ]
    return B.page("005", "Connectors", "Connectors: Google, Microsoft, Apple, Zoom", "Design",
                  "How the Daily apps extend the systems Fred already uses: what is open for personal accounts, how changes flow in and out, and what phase 1 includes.", s)


def add(app_module):
    a = B.load(app_module)
    docs = B.REPOS / a.NAME / "Docs"
    (docs / "004-integration-use-cases.html").write_text(card_004(a))
    (docs / "005-connectors.html").write_text(card_005())
    idx = docs / "index.html"
    s = idx.read_text()
    if "004-integration-use-cases.html" not in s:
        short = SHORT[a.NAME]
        n = sum(1 for r in I.ROWS if r[1] == short or short in targets(r))
        tiles = f"""    <div class="card" onclick="window.location.href='004-integration-use-cases.html'">
      <div class="card-number">004</div>
      <div class="card-icon">⚡</div>
      <span class="card-tag">Design</span>
      <h2>004 · Integration use cases</h2>
      <p>{n} connections as events: what {a.NAME} sends and receives, what each creates in which app, the outside system it touches, and its phase. Plus the whole suite's catalog.</p>
      <div class="card-footer"><span class="status">Ready</span><a class="card-link" href="004-integration-use-cases.html">Open →</a></div>
    </div>
    <div class="card" onclick="window.location.href='005-connectors.html'">
      <div class="card-number">005</div>
      <div class="card-icon">🔌</div>
      <span class="card-tag">Design</span>
      <h2>005 · Connectors</h2>
      <p>Google, Microsoft, Apple and Zoom for personal accounts: what is open, how changes flow in and out, permissions, cost, and phase 1 at near-zero cost.</p>
      <div class="card-footer"><span class="status">Ready</span><a class="card-link" href="005-connectors.html">Open →</a></div>
    </div>
"""
        s = s.replace("  </div>\n  <footer", tiles + "  </div>\n  <footer", 1)
        s = s.replace("It is the same in every Daily repo.</p>", "It is the same in every Daily repo. Card 004 is every connection as an event; card 005 the connectors to Google, Microsoft and others.</p>")
        idx.write_text(s)
    print(a.NAME, "cards 004 and 005 written")


spec = importlib.util.spec_from_file_location("integrations", HERE / "integrations.py")
I = importlib.util.module_from_spec(spec)
spec.loader.exec_module(I)
I.OAUTH.insert(3, "Google's OAuth app is set to \"In production\" (not \"Testing\"), because tokens of apps in Testing expire after 7 days; for one user it stays unverified, which is allowed.")

if __name__ == "__main__":
    for m in sys.argv[1:]:
        add(m)
