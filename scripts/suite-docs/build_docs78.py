"""DailyDocuments cards 007 (requirements) and 008 (data model), and their tiles. Run after build.py, build45.py and build6.py.
Public-safe: no account IDs, resource names or emails (build_public_suite.py publishes it under /daily/)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import build as B  # noqa: E402
B.DATE = "Dec 29, 2026"

REQ_HERO = ("Version 1 is a Finder and an assistant around Google Docs, Sheets and PDFs in Fred's own Drive: one list, search by meaning, "
            "create from a template or a note, export to PDF, ask and summarize, and changes proposed as comments or copies, never made silently.")
HOW = [
    "Fred writes in Google Docs and Sheets (and later Word and Excel). DailyDocuments does not have its own editor (Mode: Wrap, card 003).",
    "Version 1 is built in two steps: 1a (Google: Docs, Sheets, PDFs) now, 1b (Microsoft: Word, Excel, OneDrive) next.",
    "Each requirement traces to a use case (card 002) or an integration event (card 004).",
]
FR = [
    ("FR-D01", "Connect Fred's Google account once (OAuth, offline access); disconnect at any time", "UC-D18", "Must · 1a"),
    ("FR-D02", "One list of Docs, Sheets, PDFs, Word and Excel files in Drive, newest first, filtered by type, kept fresh every hour and on Refresh", "UC-D18, UC-D20", "Must · 1a"),
    ("FR-D03", "Search by meaning and by words across titles and text (PDF text included)", "UC-D14", "Must · 1a"),
    ("FR-D04", "Open any file in Google's editor (on the iPhone, in the Google app)", "UC-D01", "Must · 1a"),
    ("FR-D05", "Create a Doc or Sheet: blank, or from a template (proposal, agenda, minutes, status; budget and tracker sheets)", "UC-D01, UC-D02, UC-D19", "Must · 1a"),
    ("FR-D06", "Draft a new Doc from an instruction, using Fred's notes and documents as sources, with the sources listed", "UC-D11", "Must · 1a"),
    ("FR-D07", "A note sent from DailyNotes becomes a drafted Doc, linked both ways", "IU-03", "Must · 1a"),
    ("FR-D08", "Summarize one file; ask a question about one file or all files, answered with citations", "UC-D14", "Must · 1a"),
    ("FR-D09", "Change by instruction, proposed only: as a comment with the new wording, or as a copy with the change made", "UC-D12", "Must · 1a"),
    ("FR-D10", "Export a Doc or Sheet as a PDF saved next to it in Drive", "UC-D17", "Must · 1a"),
    ("FR-D11", "Morning task: files changed since yesterday and open comments from others", "UC-D20, IU-10", "Must · 1a"),
    ("FR-D12", "Word, Excel and OneDrive through Microsoft Graph, in the same list", "UC-D18, IU-16", "Must · 1b"),
    ("FR-D13", "Agenda and minutes created for calendar events and meetings", "UC-D19, IU-11, IU-12", "After DailyCalendar"),
    ("FR-D14", "Fact check against sources; what changed since I last read it; edit by voice", "UC-D13, UC-D15, UC-D16", "Later"),
]
NFR = [
    ("NFR-D1", "Privacy", "Files stay in Google; AWS keeps titles, links, the first 6,000 characters for search, and a search vector"),
    ("NFR-D2", "Access", "Only behind the website's sign-in with MFA; the Google refresh token is an encrypted setting no person reads"),
    ("NFR-D3", "Safety", "The agent never edits or shares a file; it creates new files, comments and copies only"),
    ("NFR-D4", "Cost", "Nothing billed while idle beyond cents; under $1 a month at Fred's size"),
    ("NFR-D5", "Speed", "The list opens in under 2 seconds; a draft in under 20"),
]
BUILD = [
    ("Editor", "Google Docs and Sheets (Wrap)", "Word and Excel in 1b; our own editor only if ever needed"),
    ("Google access", "Drive, Docs and Sheets REST APIs with Fred's own OAuth app", "Microsoft Graph in 1b"),
    ("Text of PDFs and Word files", "Drive converts a temporary copy to a Doc, reads its text, deletes the copy", "Textract if conversion is not good enough"),
    ("Search", "Titan embeddings (512) in DynamoDB plus word match, as DailyNotes", "S3 Vectors past a few thousand files"),
    ("Model", "Nova Lite", "Any Bedrock model, by setting"),
    ("Freshness", "Hourly sync of changed files, and Refresh", "Drive push notifications"),
]
SETTINGS = """/daily/dailydocuments/features/{draft,ask,propose,export}/enabled   true
/daily/dailydocuments/agent/model                                  us.amazon.nova-lite-v1:0
/daily/dailydocuments/agent/embed-model                            amazon.titan-embed-text-v2:0
/daily/dailydocuments/google/client-id                             (Fred's OAuth app)
/daily/dailydocuments/secret/google/client-secret                  (encrypted; Fred sets it with scripts/google-setup.py)
/daily/dailydocuments/secret/google/refresh-token                  (encrypted; written when Fred connects)
/daily/suite/integrations/IU-03/enabled                            true"""
ACCEPT = [
    "Fred connects Google once and sees his recent Docs, Sheets and PDFs in one list on the Mac and the iPhone.",
    "Search finds a file by meaning, including a PDF's text.",
    "New from template and Draft create real Google files that open in Google's editor.",
    "→ Document in DailyNotes creates a drafted Doc and the note shows its link.",
    "A proposed change appears as a comment or a copy; the original text is unchanged.",
    "Export as PDF saves a PDF next to the original.",
    "The morning run shows changed files and open comments.",
]
DM_HERO = "What DailyDocuments keeps (links and a search index, never the files), how it is keyed, and the events in and out."
ER = """erDiagram
    USER ||--o{ FILE : "indexes"
    USER ||--|| CONNECTION : "has"
    FILE ||--o{ LINK : "linked to"
    USER ||--o{ INBOX_EVENT : "received"
"""
ENTITIES = [
    ("FILE", "Provider (google, later microsoft), file ID, kind (doc, sheet, pdf, word, excel), title, URL, modified, owner, open comments from others, first 6,000 characters of text, embedding, linked note"),
    ("CONNECTION", "Which account is connected and when it last synced; the refresh token itself is an encrypted setting, not in the table"),
    ("LINK", "From a file to a note or (later) a calendar event: dailynotes:note:..., dailycalendar:event:..."),
    ("INBOX_EVENT", "The ID of each event received, so each acts once (kept 7 days)"),
]
KEYS = [
    ("File", "USER#fred", "FILE#google#<file id>", "Read all for the list and search (one person's size)"),
    ("Sync state", "USER#fred", "SYNC#google", "Last sync time"),
    ("OAuth state", "STATE#<random>", "META", "Kept 10 minutes (TTL) to check the Google callback"),
    ("Inbox event", "INBOX#<event id>", "META", "Conditional write: acts once; kept 7 days"),
]
EVENTS_OUT = [
    ("document.created", "A Doc or Sheet is created (template, draft, from a note)", "file ID, title, URL, note ID", "DailyNotes (adds the link), later DailyCalendar"),
    ("document.comment.assigned", "Sync finds a new open comment from someone else", "file ID, title, count", "DailyNotes (a review to-do, 1b)"),
]
EVENTS_IN = [
    ("note.promote.requested", "DailyNotes → Document", "A drafted Doc from the note, linked both ways (IU-03)"),
    ("note.agenda.item.added", "DailyNotes label agenda", "Kept for DailyCalendar's agendas (after DailyCalendar)"),
]


def card_007():
    fr = '<div class="card flush"><table>\n<tr><th>ID</th><th>Requirement</th><th>Traces to</th><th>Priority</th></tr>\n'
    for i, t, tr, p in FR:
        cls = "lean" if p.startswith("Must") else "open"
        fr += f'<tr><td><b style="white-space:nowrap">{i}</b></td><td>{B.e(t)}</td><td>{B.e(tr)}</td><td style="white-space:nowrap"><span class="pill {cls}">{B.e(p)}</span></td></tr>\n'
    fr += "</table></div>\n"
    s = [
        ("how", "How to read this", B.ul(HOW)),
        ("fr", "Functional requirements", fr),
        ("nfr", "Quality targets", B.table(["ID", "Quality", "Target"], NFR)),
        ("build", "Version 1 build choices", B.table(["Part", "Version 1", "Later, by a setting"], BUILD)),
        ("settings", "Settings", f'<div class="card"><b>DailyDocuments settings (SSM Parameter Store)</b><pre class="code">{B.e(SETTINGS)}</pre></div>\n'),
        ("accept", "Done means", B.ul(ACCEPT, ordered=True)),
    ]
    return B.page("007", "Requirements", "DailyDocuments: requirements", "Design", REQ_HERO, s)


def card_008():
    er = ('<div class="diagram"><h4>What is stored</h4><div class="mermaid">\n'
          "%%{init: {'themeVariables': {'primaryColor':'#e8eef7','mainBkg':'#e8eef7','nodeBorder':'#0c2340','primaryTextColor':'#0c2340','lineColor':'#475569'}}}%%\n"
          + ER + "</div></div>\n")
    s = [
        ("choice", "Where it lives", B.ul(["The files stay in Google Drive (later OneDrive). DailyDocuments keeps an index: links, titles, a little text and a search vector.",
                                          "DynamoDB on demand, one table, point-in-time recovery: nothing to pay while idle.",
                                          "The Google refresh token is an encrypted SSM setting, written only by the sign-in callback."])),
        ("er", "Entities", er + B.table(["Entity", "What it holds"], ENTITIES)),
        ("keys", "Keys", B.table(["Item", "PK", "SK", "Use"], KEYS)),
        ("events", "Events out and in", B.table(["Event out", "When", "Carries", "Used by"], EVENTS_OUT)
         + B.table(["Event in", "From", "Does"], EVENTS_IN)
         + '<div class="note">Events carry IDs, titles and links, never a document\'s text.</div>\n'),
        ("delete", "Disconnect and delete", B.ul(["Disconnect deletes the refresh token and the index; Google files are untouched.",
                                                 "A file deleted or trashed in Drive drops out of the list at the next sync."])),
    ]
    return B.page("008", "Data model", "DailyDocuments: data model", "Design", DM_HERO, s)


def main():
    docs = B.REPOS / "DailyDocuments" / "Docs"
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
      <p>{len(FR)} requirements for a Finder and assistant around Google Docs, Sheets and PDFs (1a), then Word and Excel (1b); quality targets, build choices, settings and done-means.</p>
      <div class="card-footer"><span class="status">Ready</span><a class="card-link" href="007-requirements.html">Open →</a></div>
    </div>
    <div class="card" onclick="window.location.href='008-data-model.html'">
      <div class="card-number">008</div>
      <div class="card-icon">🗂</div>
      <span class="card-tag">Design</span>
      <h2>008 · Data model</h2>
      <p>An index, never the files: one DynamoDB table, keys, the encrypted Google connection, and events in and out.</p>
      <div class="card-footer"><span class="status">Ready</span><a class="card-link" href="008-data-model.html">Open →</a></div>
    </div>
"""
        idx.write_text(s.replace("  </div>\n  <footer", tiles + "  </div>\n  <footer", 1))
    print("DailyDocuments cards 007 and 008 written")


if __name__ == "__main__":
    main()
