"""DailyCalendar cards 007 (requirements) and 008 (data model), and their tiles. Run after build.py, build45.py and build6.py.
Public-safe: no account IDs, resource names or emails (build_public_suite.py publishes it under /daily/)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import build as B  # noqa: E402
import build_docs78 as D  # noqa: E402  (same table and tile helpers)
B.DATE = "Dec 29, 2026"

REQ_HERO = ("Version 1 is a day and week view over Fred's Google Calendar with an assistant that does what he types at once (with Undo), "
            "links each event to its documents and notes, makes agendas, adds drafts from DailyNotes, and briefs him on the iPhone 10 minutes before.")
HOW = [
    "Fred's calendar stays Google Calendar; he keeps using its apps (Mode: Wrap, card 003).",
    "One Google connection serves DailyDocuments and DailyCalendar (Fred connects once).",
    "Fred chose speed over approval: a typed or spoken request is carried out at once, and every change has Undo.",
    "Version 1a is Google only; 1b adds Outlook and focus time.",
]
FR = [
    ("FR-C01", "Today and the next 7 days from every calendar Fred shows in Google, in St. Louis time", "UC-C01, UC-C03, UC-C04", "Must · 1a"),
    ("FR-C02", "Each event shows its documents (attachments and matching files from DailyDocuments) and notes (matching notes and open to-dos)", "IU-20, IU-21", "Must · 1a"),
    ("FR-C03", "Make agenda: a Google Doc from the agenda template and Fred's notes, attached to the event", "UC-C22, IU-11, IU-20", "Must · 1a"),
    ("FR-C04", "Attach any document from the DailyDocuments list to an event", "IU-20", "Must · 1a"),
    ("FR-C05", "Do what Fred types: book, move, cancel, rename an event, at once, with Undo", "UC-C01, UC-C13, UC-C14", "Must · 1a"),
    ("FR-C06", "Answer \"when am I free\" and \"what's my day like\" from the real calendar, inside working hours", "UC-C09, UC-C15", "Must · 1a"),
    ("FR-C07", "Invite people only by an email the calendar already knows from Fred's events, or one he types", "UC-C08", "Must · 1a"),
    ("FR-C08", "A meeting found in a note (→ Calendar in DailyNotes) is added to Google Calendar, linked to the note", "IU-02", "Must · 1a"),
    ("FR-C09", "10 minutes before an event: a briefing to the iPhone (who, agenda link, open to-dos), with its own switch", "UC-C17, IU-25", "Must · 1a"),
    ("FR-C10", "Morning task: today's events, the first one, and overlaps", "UC-C19", "Must · 1a"),
    ("FR-C11", "Outlook calendar through Microsoft Graph; focus time kept and defended; to-dos time-boxed into free blocks", "UC-C16, UC-C18, IU-01, IU-27", "Must · 1b"),
    ("FR-C12", "Booking pages; travel time; follow-up holds after meetings", "UC-C10, UC-C11, IU-12", "Later"),
]
NFR = [
    ("NFR-C1", "Reversible", "Every change made by the assistant has Undo for 24 hours"),
    ("NFR-C2", "Privacy", "Events are read live from Google; AWS keeps only Undo records (1 day), briefing markers (2 days) and links"),
    ("NFR-C3", "Access", "Only behind the website's sign-in with MFA"),
    ("NFR-C4", "Cost", "Under $1 a month (the briefing check runs every 5 minutes, inside the free tier)"),
    ("NFR-C5", "Speed", "The week view in under 2 seconds; a typed request done in under 10"),
]
BUILD = [
    ("Calendar", "Google Calendar API with the shared Google connection", "Outlook through Microsoft Graph in 1b"),
    ("Assistant", "Nova Lite turns the request into one checked action (create, move, cancel, rename, free, answer)", "Any Bedrock model, by setting"),
    ("Links", "Word match on title and people against DailyDocuments' index and DailyNotes", "Meaning search, by setting"),
    ("Agenda", "Asked of DailyDocuments by an event (calendar.agenda.requested); it writes the Doc and attaches it", "Same"),
    ("Briefing", "A check every 5 minutes; the briefing goes into DailyNotes' phone queue", "Per-event schedules"),
]
SETTINGS = """/daily/dailycalendar/features/{command,agenda,briefing}/enabled   true
/daily/dailycalendar/hours/start   08:00      working hours for "when am I free"
/daily/dailycalendar/hours/end     18:00
/daily/dailycalendar/agent/model   us.amazon.nova-lite-v1:0
/daily/dailynotes/phone/briefings  true       the iPhone switch
/daily/suite/integrations/IU-02/enabled   true"""
ACCEPT = [
    "Fred sees today and this week from Google Calendar on the Mac and the iPhone.",
    "Each event lists its documents and notes; Make agenda attaches a Doc to the event.",
    "\"Book 30 minutes with Alex Tuesday at 10\" appears in Google Calendar at once; Undo removes it.",
    "\"When am I free Thursday for an hour?\" answers from the real calendar.",
    "→ Calendar in DailyNotes adds the event, linked to the note.",
    "A briefing reaches the iPhone before an event.",
]
DM_HERO = "DailyCalendar keeps almost nothing: Google Calendar is the record. AWS holds Undo records, briefing markers and links."
ER = """erDiagram
    USER ||--o{ UNDO : "can undo"
    USER ||--o{ BRIEFED : "was briefed"
    EVENT ||--o{ LINK : "has"
    USER ||--o{ INBOX_EVENT : "received"
"""
ENTITIES = [
    ("EVENT", "Read live from Google Calendar (not stored): title, time, people, location, description, attachments"),
    ("UNDO", "What the assistant changed and how to reverse it: the action, the event, its state before; kept 24 hours"),
    ("BRIEFED", "Which events already had their iPhone briefing; kept 2 days"),
    ("LINK", "Stored in Google itself: attachments on the event, and a note link in its description"),
    ("INBOX_EVENT", "The ID of each event received, so each acts once (kept 7 days)"),
]
KEYS = [
    ("Undo", "USER#fred", "UNDO#<time>#<id>", "Latest first; TTL 24 hours"),
    ("Briefed", "BRIEF#<event id>#<start>", "META", "Conditional write: one briefing per event start; TTL 2 days"),
    ("Inbox event", "INBOX#<event id>", "META", "Conditional write: acts once; TTL 7 days"),
]
EVENTS_OUT = [
    ("calendar.event.created", "The assistant or a note adds an event", "event ID, title, start, note ID", "DailyNotes (link back), later DailyMeetings"),
    ("calendar.agenda.requested", "Make agenda", "event ID, title, start, people", "DailyDocuments (writes and attaches the agenda)"),
]
EVENTS_IN = [
    ("note.meeting.detected", "DailyNotes → Calendar", "The event in Google Calendar, linked to the note (IU-02)"),
    ("document.created (how: agenda)", "DailyDocuments", "Nothing to do: the agenda is already attached to the event"),
]


def main():
    D.FR, D.NFR, D.BUILD, D.SETTINGS, D.ACCEPT, D.HOW, D.REQ_HERO = FR, NFR, BUILD, SETTINGS, ACCEPT, HOW, REQ_HERO
    D.ER, D.ENTITIES, D.KEYS, D.EVENTS_OUT, D.EVENTS_IN, D.DM_HERO = ER, ENTITIES, KEYS, EVENTS_OUT, EVENTS_IN, DM_HERO
    c7 = D.card_007().replace("DailyDocuments: requirements", "DailyCalendar: requirements").replace("DailyDocuments settings", "DailyCalendar settings")
    c8 = D.card_008().replace("DailyDocuments: data model", "DailyCalendar: data model")
    c8 = c8.replace("The files stay in Google Drive (later OneDrive). DailyDocuments keeps an index: links, titles, a little text and a search vector.",
                    "Events stay in Google Calendar and are read live. DailyCalendar stores only Undo records, briefing markers and inbox IDs.")
    c8 = c8.replace("The Google refresh token is an encrypted SSM setting, written only by the sign-in callback.",
                    "The Google connection is shared with DailyDocuments (one encrypted setting).")
    c8 = c8.replace("Disconnect deletes the refresh token and the index; Google files are untouched.", "Disconnecting Google in DailyDocuments stops both apps; nothing in Google is removed.")
    c8 = c8.replace("A file deleted or trashed in Drive drops out of the list at the next sync.", "Undo records and briefing markers expire on their own (24 hours, 2 days).")
    c8 = c8.replace("a document\\'s text", "an event's description").replace("a document's text", "an event's description")
    docs = B.REPOS / "DailyCalendar" / "Docs"
    (docs / "007-requirements.html").write_text(c7)
    (docs / "008-data-model.html").write_text(c8)
    idx = docs / "index.html"
    s = idx.read_text()
    if "007-requirements.html" not in s:
        tiles = f"""    <div class="card" onclick="window.location.href='007-requirements.html'">
      <div class="card-number">007</div>
      <div class="card-icon">✅</div>
      <span class="card-tag">Design</span>
      <h2>007 · Requirements</h2>
      <p>{len(FR)} requirements: a week view over Google Calendar, an assistant that does what you type with Undo, links to documents and notes, agendas, and iPhone briefings.</p>
      <div class="card-footer"><span class="status">Ready</span><a class="card-link" href="007-requirements.html">Open →</a></div>
    </div>
    <div class="card" onclick="window.location.href='008-data-model.html'">
      <div class="card-number">008</div>
      <div class="card-icon">🗂</div>
      <span class="card-tag">Design</span>
      <h2>008 · Data model</h2>
      <p>Google Calendar is the record; AWS keeps Undo records, briefing markers and inbox IDs, and the events between the apps.</p>
      <div class="card-footer"><span class="status">Ready</span><a class="card-link" href="008-data-model.html">Open →</a></div>
    </div>
"""
        idx.write_text(s.replace("  </div>\n  <footer", tiles + "  </div>\n  <footer", 1))
    print("DailyCalendar cards 007 and 008 written")


if __name__ == "__main__":
    main()
