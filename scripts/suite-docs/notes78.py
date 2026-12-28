"""DailyNotes cards 007 (requirements) and 008 (data model): content."""

REQ_HERO = ("What DailyNotes version 1 must do, how well, how it is configured, and how we know it is done. Each requirement traces to a use case "
            "(card 002) or an integration event (card 004).")

REQ_HOW = [
    "Version 1 is the Keep rows of card 002 plus the P1 integration events of card 004, built in two steps: 1a now, 1b next.",
    "Must: version 1 fails without it. Later: designed now, built after version 1.",
    "Every Must gets an automated test against real AWS, with made-up notes, before Fred uses his own.",
    "DailyNotes' morning digest is a tile on the Daily Tasks dashboard, next to the AWS costs tile, through the dailytask/1 standard.",
]

FR = [
    ("FR-N01", "Create, edit, delete, pin, archive and color text notes and checklists", "UC-N01, UC-N02, UC-N07", "Must · 1a"),
    ("FR-N02", "Labels: add, remove; filter by label", "UC-N07", "Must · 1a"),
    ("FR-N03", "Capture by voice or text: the agent files it as note, to-do or reminder, with a due date and labels, and says what it did", "UC-N03", "Must · 1a"),
    ("FR-N04", "Checklist items can have an owner, a due date and a source (typed, voice, meeting, document, task)", "UC-N15", "Must · 1a"),
    ("FR-N05", "Search by words and label, with results in under 2 seconds", "UC-N10", "Must · 1a"),
    ("FR-N06", "Ask your notes: answers only from Fred's notes, each claim cited to a note; says so when the notes don't cover it", "UC-N11", "Must · 1a"),
    ("FR-N07", "A daily task (dailytask/1) for the morning digest: due today, overdue, new from other apps, shown on the Daily Tasks dashboard", "UC-N16, IU-08", "Must · 1a"),
    ("FR-N08", "Send an event for every change (note created, updated, deleted; to-do created and completed)", "IU-01, IU-05, IU-07", "Must · 1a"),
    ("FR-N09", "Receive to-dos from other apps and create them once, with a link back (first: a daily task that warns, IU-40)", "IU-10, IU-31, IU-40", "Must · 1a"),
    ("FR-N10", "Export everything as JSON (1a) and Markdown (1b)", "UC-N21", "Must · 1a"),
    ("FR-N11", "Settings (SSM) for features, models and integration events, changed without a deploy", "Card 003", "Must · 1a"),
    ("FR-N12", "The app's page on the website, behind the same Sign in as the Daily Tasks dashboard", "Card 003", "Must · 1a"),
    ("FR-N13", "Import Google Keep from a Takeout export", "UC-N20, IU-50", "Must · 1b"),
    ("FR-N14", "Time reminders with repeats, by Mac notification and iMessage", "UC-N12", "Must · 1b"),
    ("FR-N15", "Auto-labels and links suggested by the agent", "UC-N08", "Must · 1b"),
    ("FR-N16", "Find a meeting in a note and send it to DailyCalendar as a draft; send a note to DailyDocuments", "IU-02, IU-03, IU-04", "Must · 1b"),
    ("FR-N17", "Images in notes with their text searchable; merge duplicates; place and event reminders; sharing; Wrap OneNote", "UC-N04, N09, N13, N14, N17", "Later"),
]

NFR = [
    ("NFR-N01", "Speed, text", "A note saves in under 1 s (it is embedded for search as it saves); search answers in under 2 s; \"ask your notes\" answers in under 5 s"),
    ("NFR-N02", "Speed, voice", "From Fred stopping speaking to the agent saying what it saved: under 3 s"),
    ("NFR-N03", "Cost", "Under $1 a month at Fred's use (about 1,000 notes, 300 captures and 200 questions a month); nothing that bills while idle"),
    ("NFR-N04", "Privacy", "Only Fred can reach his notes (the website sign-in with MFA); voice is recognized in the browser and no audio is kept; notes never used to train models"),
    ("NFR-N05", "Durability", "Deleted notes recoverable for 30 days; point-in-time recovery on the table"),
    ("NFR-N06", "Events", "An event reaches the bus within a few seconds of a change; each received event acts once even if delivered twice; no echo loops"),
    ("NFR-N07", "Phone", "The page works in Safari on the iPhone"),
    ("NFR-N08", "Leaving", "Export of everything works at any time, in open formats"),
]

BUILD = [
    ("Voice", "The browser's own speech recognition (free, Chrome and Safari); text goes to the agent", "Amazon Transcribe, by a setting, if recognition isn't good enough"),
    ("Search vectors", "Stored with each note in DynamoDB (Titan embeddings), compared in the Lambda", "S3 Vectors, by a setting, past a few thousand notes"),
    ("Agent model", "Amazon Nova Lite on Bedrock (no subscription step, cents a month)", "Another approved model, by a setting"),
    ("Page and API", "The page at /docs2/dailynotes/ and the API at /docs2/dailynotes/api/, both behind the existing sign-in", "Unchanged later"),
]

SETTINGS = """/daily/dailynotes/features/voice/engine            browser    (browser; transcribe later)
/daily/dailynotes/features/ask/enabled             true
/daily/dailynotes/features/capture/enabled         true
/daily/dailynotes/agent/model                      us.amazon.nova-lite-v1:0
/daily/dailynotes/agent/embed-model                amazon.titan-embed-text-v2:0
/daily/dailynotes/retention/deleted-days           30
/daily/suite/integrations/IU-40/enabled            true       (a warning daily task becomes a to-do)"""

ACCEPT = [
    "Fred says \"call the bank about the form by Friday\" and sees a to-do due Friday, and the agent tells him what it saved.",
    "\"What did I decide about the Moodle server?\" is answered from the notes with a citation; a question the notes don't cover says so.",
    "A warning from a daily task appears once as a to-do, even when its event is delivered twice.",
    "The DailyNotes digest tile appears on the Daily Tasks dashboard next to AWS costs.",
    "Turning \"ask\" off in SSM takes effect within a minute, without a deploy.",
    "Export returns every note; taking the compute down and back up keeps every note.",
]

DM_HERO = "What DailyNotes stores, how it is keyed, how its events go out and come in, and how notes are exported and deleted."

DM_CHOICE = [
    "DynamoDB on demand, one table for notes and everything attached to them: nothing to pay while idle, millisecond reads, the same choice as Education and DailyTasks.",
    "Each note carries a 512-number embedding for search and questions; at version 1's size the Lambda compares them directly, so no vector store is needed yet.",
    "Events leave through the table's change stream, so a note is never saved without its event, or the event sent without the note (the outbox pattern).",
]

ER = """erDiagram
    USER ||--o{ NOTE : "owns"
    NOTE ||--o{ CHECKITEM : "has"
    NOTE }o--o{ LABEL : "tagged"
    NOTE ||--o{ LINK : "links to"
    CHECKITEM ||--o| LINK : "came from"
    USER ||--o{ INBOX_EVENT : "received"
"""

ENTITIES = [
    ("NOTE", "Title, body (Markdown), type (note or checklist), color, pinned, archived, deleted-at, labels, source, embedding, created, updated, version"),
    ("CHECKITEM", "Text, done, owner, due date, order, source (typed, voice, meeting, document, task), link back to the source item; stored inside its note"),
    ("LABEL", "A name on a note (version 1 keeps labels on the note itself)"),
    ("LINK", "From a note or item to another Daily item (dailytasks:task:..., dailycalendar:event:...) or an outside one (keep:...)"),
    ("INBOX_EVENT", "The ID of each event received, so each acts once (kept 7 days)"),
]

KEYS = [
    ("Note", "USER#fred", "NOTE#<note id>", "GSI1: USER#fred / UPD#<time> (recent first)"),
    ("Open to-do", "the note, plus TODO#fred", "DUE#<date>#<note id>#<item>", "GSI2 on todo_pk / todo_sk: open to-dos by due date"),
    ("Received event", "INBOX#<event id>", "META", "Conditional write: a second delivery finds it and stops; TTL 7 days"),
]

ACCESS = [
    ("Open the app", "Recent notes", "GSI1 query, newest first"),
    ("Today's list (UC-N15)", "Open to-dos due today or before", "GSI2 query up to today"),
    ("A label (UC-N07)", "Notes with that label", "Recent notes filtered by label (version 1 size)"),
    ("Search (UC-N10)", "Words or meaning", "Embedding of the query compared with every note's, plus exact word matches"),
    ("Ask your notes (UC-N11)", "Passages with note IDs", "The 8 closest notes, then the model answers only from them with [n] citations"),
    ("Morning digest (FR-N07)", "Due today, overdue, new since yesterday", "GSI2 query, plus notes created since yesterday with a source other than typed"),
    ("Export (UC-N21)", "Everything", "Query USER#fred"),
]

OUTBOX = """flowchart LR
    A["Notes API and agent<br/>save a change"]:::core --> T[("DynamoDB table<br/>dailynotes")]:::data
    T -- "change stream" --> PIPE["EventBridge Pipe<br/>notes only, no bodies"]:::svc
    PIPE --> BUS["daily-suite bus"]:::svc
    BUS --> OTHER["Other Daily apps<br/>as they are built"]:::ext
    RUN["DailyTask runner"]:::ext -- "dailytask.task.warn" --> BUS
    BUS -- "rule: to-dos for Notes" --> IN["Inbox Lambda"]:::core
    IN --> CHK{"Seen this<br/>event id?"}:::gov
    CHK -- "no" --> T
    CHK -- "yes" --> STOP["Stop"]:::svc"""

EVENTS_OUT = [
    ("note.created / note.updated / note.deleted", "Every change", "Note id, type, labels, title (no body)", "Suite search, DailyDocuments (when built)"),
    ("note.todo.created / note.todo.completed", "A checklist item with a due date is added, or checked off", "Note id, item, due date, source link", "DailyCalendar (IU-01), DailyMeetings (IU-05), when built"),
]

EVENTS_IN = [
    ("dailytask.task.warn", "DailyTasks runner", "A to-do \"Look at: <task title>\" due today, linked to the task (IU-40)"),
    ("meeting.action.assigned", "DailyMeetings (when built)", "A to-do with owner and due date (IU-31)"),
    ("document.comment.assigned", "DailyDocuments (when built)", "A review to-do (IU-10)"),
]

DELETE = [
    "Deleting a note sets deleted-at; it is hidden at once and removed for good after 30 days (a setting).",
    "Export: one JSON file with every note (1a); Markdown files, one per note, in 1b.",
    "Other apps keep only links, which then show \"note deleted\".",
]
