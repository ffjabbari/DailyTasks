"""DailyNotes cards 007 (requirements) and 008 (data model), and their tiles. Run after build.py, build45.py and build6.py."""
import importlib.util, pathlib, sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import build as B  # noqa: E402

spec = importlib.util.spec_from_file_location("notes78", HERE / "notes78.py")
N = importlib.util.module_from_spec(spec)
spec.loader.exec_module(N)


def pill(p):
    return f'<span class="pill {"lean" if p.startswith("Must") else "open"}">{B.e(p)}</span>'


def fr_table():
    out = '<div class="card flush"><table>\n<tr><th>ID</th><th>Requirement</th><th>Traces to</th><th>Priority</th></tr>\n'
    for i, t, tr, p in N.FR:
        out += f'<tr><td><b style="white-space:nowrap">{i}</b></td><td>{B.e(t)}</td><td>{B.e(tr)}</td><td style="white-space:nowrap">{pill(p)}</td></tr>\n'
    return out + "</table></div>\n"


def card_007():
    s = [
        ("how", "How to read this", B.ul(N.REQ_HOW)),
        ("fr", "Functional requirements", fr_table()),
        ("nfr", "Quality targets", B.table(["ID", "Quality", "Target (to confirm when built)"], N.NFR)),
        ("build", "Version 1 build choices", B.table(["Part", "Version 1", "Switch later by a setting"], N.BUILD)),
        ("settings", "Settings", '<div class="card"><b>DailyNotes settings (SSM Parameter Store, card 003)</b>'
         f'<pre class="code">{B.e(N.SETTINGS)}</pre></div>\n'),
        ("accept", "Done means", B.ul(N.ACCEPT, ordered=True)),
    ]
    return B.page("007", "Requirements", "DailyNotes: requirements", "Design", N.REQ_HERO, s)


def card_008():
    er = ('<div class="diagram"><h4>What is stored and how it relates</h4><div class="mermaid">\n'
          "%%{init: {'themeVariables': {'primaryColor':'#e8eef7','mainBkg':'#e8eef7','nodeBorder':'#0c2340','primaryTextColor':'#0c2340','lineColor':'#475569'}}}%%\n"
          + N.ER + "</div></div>\n")
    s = [
        ("choice", "Where it lives", B.ul(N.DM_CHOICE)),
        ("er", "Entities", er + B.table(["Entity", "What it holds"], N.ENTITIES)),
        ("keys", "Keys", '<p style="margin-bottom:10px">One DynamoDB table, <code>dailynotes</code>, on demand, with point-in-time recovery. '
         "Fred is the only user in version 1; the user is still in every key.</p>\n" + B.table(["Item", "PK", "SK", "Index or note"], N.KEYS)),
        ("access", "Access patterns", B.table(["Use", "Needs", "How"], N.ACCESS)),
        ("events", "Events out and in", B.diagram("A change leaves with its event; an incoming event acts once", N.OUTBOX)
         + B.table(["Event out", "When", "Carries", "Used by"], N.EVENTS_OUT)
         + B.table(["Event in", "From", "Creates"], N.EVENTS_IN)
         + '<div class="note">Events carry IDs, titles and links, never a note\'s full text.</div>\n'),
        ("delete", "Delete and export", B.ul(N.DELETE)),
    ]
    return B.page("008", "Data model", "DailyNotes: data model", "Design", N.DM_HERO, s)


def main():
    docs = B.REPOS / "DailyNotes" / "Docs"
    (docs / "007-requirements.html").write_text(card_007())
    (docs / "008-data-model.html").write_text(card_008())
    idx = docs / "index.html"
    s = idx.read_text()
    if "007-requirements.html" not in s:
        tiles = f"""    <div class="card" onclick="window.location.href='007-requirements.html'">
      <div class="card-number">007</div>
      <div class="card-icon">✅</div>
      <span class="card-tag">Design</span>
      <h2>007 · Requirements</h2>
      <p>{len(N.FR)} requirements traced to use cases and integration events (1a now, 1b next), quality targets, version 1 build choices, settings and done-means.</p>
      <div class="card-footer"><span class="status">Ready</span><a class="card-link" href="007-requirements.html">Open →</a></div>
    </div>
    <div class="card" onclick="window.location.href='008-data-model.html'">
      <div class="card-number">008</div>
      <div class="card-icon">🗂️</div>
      <span class="card-tag">Design</span>
      <h2>008 · Data model</h2>
      <p>One DynamoDB table, keys and indexes, access patterns, events out through the change stream and in exactly once, delete and export.</p>
      <div class="card-footer"><span class="status">Ready</span><a class="card-link" href="008-data-model.html">Open →</a></div>
    </div>
"""
        idx.write_text(s.replace("  </div>\n  <footer", tiles + "  </div>\n  <footer", 1))
    print("DailyNotes cards 007 and 008 written")


if __name__ == "__main__":
    main()
