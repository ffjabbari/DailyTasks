"""Adds card 006 (how the Daily suite compares with Google and Microsoft for an individual) to each Daily app, and its tile."""
import importlib.util, pathlib, sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import build as B  # noqa: E402

spec = importlib.util.spec_from_file_location("compare", HERE / "compare.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)

COUNTERPART = {"DailyNotes": "Google Keep and OneNote", "DailyDocuments": "Google Docs and Word", "DailyCalendar": "Google Calendar and Outlook",
               "DailyMeetings": "Google Meet and Teams"}


def three(headers, rows):
    return B.table(headers, rows)


def card_006(a):
    links = '<div class="card"><ul>' + "".join(f'<li><a href="{u}">{B.e(t)}</a></li>' for t, u in C.SOURCES) + "</ul></div>\n"
    s = [
        ("scope", "What this compares", B.ul(C.SCOPE)),
        ("plans", "What one person can get today", B.table(["Plan", "Price (US)", "What it adds for an individual"], C.PLANS)),
        ("app", f"{a.NAME} next to {COUNTERPART[a.NAME]}", B.table(["Feature", "Google (personal)", "Microsoft (personal)", a.NAME], C.PER_APP[a.NAME])),
        ("integration", "Integration and agents: the real difference", B.table(["For one person", "Google (personal)", "Microsoft (personal)", "Daily suite"], C.INTEGRATION)),
        ("better", "Where Google and Microsoft are better", B.ul(C.BETTER_THERE)),
        ("different", "Where the Daily suite is different", B.ul(C.DIFFERENT_HERE)),
        ("design", "What this means for our design", B.ul(C.DESIGN, ordered=True)),
        ("sources", "Sources", links + '<p class="foot">Content was rephrased from these pages for brevity. Prices are US list prices on Dec 27, 2026.</p>\n'),
    ]
    return B.page("006", "How we compare", f"{a.NAME} and the Daily suite next to Google and Microsoft", "Research", C.HERO, s)


def add(app_module):
    a = B.load(app_module)
    docs = B.REPOS / a.NAME / "Docs"
    (docs / "006-comparison.html").write_text(card_006(a))
    idx = docs / "index.html"
    s = idx.read_text()
    if "006-comparison.html" not in s:
        tile = f"""    <div class="card" onclick="window.location.href='006-comparison.html'">
      <div class="card-number">006</div>
      <div class="card-icon">⚖️</div>
      <span class="card-tag">Research</span>
      <h2>006 · How we compare</h2>
      <p>For one person on personal accounts: what Google and Microsoft give free and paid, {a.NAME} next to {COUNTERPART[a.NAME]}, how the suite's integration differs, and where they are better.</p>
      <div class="card-footer"><span class="status">Ready</span><a class="card-link" href="006-comparison.html">Open →</a></div>
    </div>
"""
        s = s.replace("  </div>\n  <footer", tile + "  </div>\n  <footer", 1)
        idx.write_text(s)
    print(a.NAME, "card 006 written")


if __name__ == "__main__":
    for m in sys.argv[1:]:
        add(m)
