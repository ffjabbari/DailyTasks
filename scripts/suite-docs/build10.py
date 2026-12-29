"""DailyNotes card 010 (version 1b: Keep import, reminders, auto-labels and links, sending to Calendar and Documents) and its tile.
Run after build9.py. Public-safe: no account IDs, resource names or emails (build_public_suite.py publishes it under /daily/)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import build as B  # noqa: E402
B.DATE = "Dec 28, 2026"

HERO = ("Version 1b adds what Keep users expect and what the suite needs: import from Google Keep, time reminders with repeats on the "
        "Mac and iPhone, labels and related notes suggested by the agent, and sending a note's meeting to DailyCalendar or the note to DailyDocuments.")
REMIND = """sequenceDiagram
    participant P as DailyNotes page
    participant T as Notes table
    participant O as Outbox (stream)
    participant S as Scheduler
    participant R as Reminder Lambda
    participant M as Mac (every 5 min)
    P->>T: save note with reminder
    T->>O: change record
    O->>S: create, update or delete schedule note-ID
    S->>R: at the time (St. Louis time)
    R->>R: email Fred, event note.reminder.due
    R->>T: queue for the Mac (kept 2 days)
    M->>R: pull (invoke-only key)
    R-->>M: due reminders, each once
    M->>M: Mac notification and iMessage"""
SEND = """flowchart LR
    N[Note] -->|Calendar| A[Agent finds the meeting]
    A -->|checked: date not past, time, length| E1[note.meeting.detected<br/>draft event]
    N -->|Document| E2[note.promote.requested]
    N -->|label agenda| E3[note.agenda.item.added]
    E1 --> BUS[daily-suite bus]
    E2 --> BUS
    E3 --> BUS
    BUS --> AR[Drafts archive, 90 days]
    AR -. replayed when built .-> C[DailyCalendar and DailyDocuments]"""
IMPORT = [
    "In Google Takeout, export Keep only. Unzip it.",
    "In DailyNotes, click <b>Import Keep</b> and pick every <code>.json</code> file in <code>Takeout/Keep</code>.",
    "The page sends them 25 at a time. Titles, text, checklists (with ticks), labels, colors, pinned, archived and the original dates come across. Each note gets the label <code>keep</code>.",
    "Trashed notes, empty notes and image-only notes are skipped (image text search is a later step).",
    "Importing the same export again adds nothing: each Keep note is remembered by a fingerprint.",
]
REMIND_ITEMS = [
    "In the note editor: <b>Remind me</b> with a date and time, once or daily, weekly, monthly or yearly.",
    "One EventBridge Scheduler schedule per note, in St. Louis time. A one-time schedule deletes itself after it fires.",
    "The outbox keeps schedules in step with the notes, so archiving or deleting a note removes its reminder whatever changed it.",
    "Delivery: an email from AWS (arrives even when the Mac sleeps), and a Mac notification plus an iMessage from the Mac within 5 minutes.",
    "Tested live on Dec 28, 2026: set at 17:40, fired at 17:43, delivered to the Mac and iPhone at 17:45.",
]
LABEL_ITEMS = [
    "<b>Suggest</b> in the editor asks the agent for up to 3 labels, preferring labels already in use. Click one to add it.",
    "The code checks every suggestion: lowercase, short, not already on the note. A failing model suggests nothing.",
    "Related notes come from the same meaning-plus-words search as Ask; only close matches are shown.",
]
SEND_ITEMS = [
    "<b>→ Calendar</b>: the agent finds a meeting (who, day, time, length). The code checks it: the date is real and not past, the time is HH:MM, 5 to 480 minutes.",
    "<b>→ Document</b>: the note is offered to DailyDocuments to become a linked document.",
    "Labeling a note <code>agenda</code> sends it to the meeting's agenda (IU-04).",
    "Events carry IDs, titles and the draft, never the note's text. Nothing reaches anyone else without Fred's OK.",
    "DailyCalendar and DailyDocuments are designed, not built. Their events wait in a 90-day archive on the bus and are replayed when the apps exist.",
]
PHONE = [
    "One phone queue in the notes table holds everything meant for Fred's iPhone: reminders, new website messages, and daily-task warnings (for example AWS costs over budget).",
    "The Mac takes the queue every 5 minutes with its invoke-only key, shows a Mac notification and sends an iMessage from Fred's own Apple ID. Items wait 2 days if the Mac is asleep.",
    "The <b>To my iPhone</b> panel in DailyNotes has one switch per kind and <b>Send a test</b>. The switches are settings (<code>phone/*</code>); the page may change only those.",
    "The morning message (summary and AWS costs) still comes from the Mac's 7:45 job.",
    "Tested live on Dec 28, 2026: a message sent through the website's contact form reached the iPhone 4 minutes later.",
]
SETTINGS = [
    ["features/import/enabled", "Keep import", "true"],
    ["features/reminders/enabled", "Reminders fire", "true"],
    ["features/autolabel/enabled", "Suggest labels and related notes", "true"],
    ["features/send/enabled", "Send to Calendar and Documents", "true"],
    ["phone/reminders, phone/messages, phone/warnings", "What goes to the iPhone (the To my iPhone panel)", "true"],
]
TESTS = [
    ["Keep import: mapping, dates, colors, skips, imports once, batch limit", "Unit tests", "Built and tested"],
    ["Reminder checks, schedule expressions, create, update and delete", "Unit tests", "Built and tested"],
    ["Outbox decides which schedules to touch (past, archived, unchanged)", "Unit tests", "Built and tested"],
    ["Fired reminder is queued once and pulled once", "Unit tests, and live Dec 28", "Built and tested"],
    ["Suggestions are checked; a failing model suggests nothing", "Unit tests, and live", "Built and tested"],
    ["Meeting drafts: checked fields, past dates refused, no note text in events", "Unit tests, and live on 5 phrasings", "Built and tested"],
    ["Features turn off by setting", "Unit tests", "Built and tested"],
    ["Website messages and warnings reach the phone queue in order; switches respected", "Unit tests, and live Dec 28", "Built and tested"],
    ["DailyCalendar and DailyDocuments act on the drafts", "Those apps", "Designed, not built"],
]


def h(items):  # items with markup are trusted HTML (written here, not user input)
    return [('!' + i) if '<' in i else i for i in items]


def main():
    s = [
        ("import", "Import Google Keep", B.ul(h(IMPORT), ordered=True)),
        ("remind", "Reminders", B.diagram("A reminder from the editor to the iPhone", REMIND) + B.ul(h(REMIND_ITEMS))),
        ("labels", "Suggested labels and related notes", B.ul(h(LABEL_ITEMS))),
        ("send", "Send to Calendar and Documents", B.diagram("Drafts for the suite, held until the apps are built", SEND) + B.ul(h(SEND_ITEMS))),
        ("phone", "To my iPhone", B.ul(h(PHONE))),
        ("settings", "Settings", B.table(["Setting (under /daily/dailynotes/)", "Turns on", "Default"], SETTINGS)),
        ("tests", "Tests", B.table(["What", "How", "Status"], TESTS)),
        ("cost", "Cost", B.ul(["Scheduler, Lambda, the email topic and the archive bill per use. The Mac's pull every 5 minutes is about 8,600 Lambda calls a month, inside the free tier.",
                                "Expected cost: under one cent a month at Fred's size."])),
    ]
    docs = B.REPOS / "DailyNotes" / "Docs"
    (docs / "010-version-1b.html").write_text(
        B.page("010", "Version 1b", "DailyNotes version 1b: Keep import, reminders, suggestions, sending", "Built and tested", HERO, s))
    idx = docs / "index.html"
    t = idx.read_text()
    if "010-version-1b.html" not in t:
        tile = """    <div class="card" onclick="window.location.href='010-version-1b.html'">
      <div class="card-number">010</div>
      <div class="card-icon">⏰</div>
      <span class="card-tag">Built and tested</span>
      <h2>010 · Version 1b</h2>
      <p>Google Keep import, time reminders with repeats on the Mac and iPhone, suggested labels and related notes, and drafts sent to DailyCalendar and DailyDocuments.</p>
      <div class="card-footer"><span class="status">Ready</span><a class="card-link" href="010-version-1b.html">Open →</a></div>
    </div>
"""
        idx.write_text(t.replace("  </div>\n  <footer", tile + "  </div>\n  <footer", 1))
    print("DailyNotes card 010 written")


if __name__ == "__main__":
    main()
