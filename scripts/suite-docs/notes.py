NAME, GOOGLE, ICON = "DailyNotes", "Google Keep", "📝"
TITLE = "DailyNotes: notes you can talk to"
HERO = ("Everything Google Keep does (notes, checklists, labels, reminders, images, voice notes, sharing), plus an agent that captures what Fred "
        "says, files it, turns it into to-dos, reminds him at the right time, and answers questions about his notes, by voice or text.")
SAY = ("DailyNotes is a superset of what Google Keep does, but an agentic AI version that supports both voice and text, DailyTaskable and "
       "connected to the other Daily apps.")
TILE_001 = "Keep's features plus an agent that captures, files, links and recalls notes by voice or text; the architecture on AWS; daily tasks; connections."
ONE_MINUTE = [
    "Talk or type a thought; the agent saves it as the right kind of note (plain note, checklist, reminder) with labels.",
    "Ask \"what did I write about the SBA demo?\" and get the answer with links to the notes.",
    "Action items from DailyMeetings and review requests from DailyDocuments land here as checklists, with owners and due dates.",
    "Every morning the Daily Tasks tab shows what is due today and what came in overnight.",
]
GOOGLE_FEATURES = [
    ("Notes and lists", "Text notes and checklists, with titles, colors and backgrounds"),
    ("Organize", "Labels, pin, archive, trash, search by text, color, label and type"),
    ("Reminders", "Time and place reminders, repeating reminders"),
    ("Media", "Images in notes, drawings, voice notes with a transcript, grab text from images"),
    ("Share", "Collaborators on a note, real-time sync across devices"),
    ("Elsewhere", "Copy a note to Google Docs, use Keep beside Docs and Gmail, web, phone and watch apps"),
]
SUPERSET = [
    ("Capture by voice, hands free", "\"Note: call the bank about the SBA form by Friday\" becomes a to-do with a due date and the label Finance"),
    ("Auto-filing", "Suggests labels, merges duplicates, links related notes, and keeps a short summary on long notes"),
    ("Ask your notes", "Answers questions across all notes with citations to the notes it used (retrieval over S3 Vectors)"),
    ("Smart reminders", "Reminds when it matters: before a related meeting, when a document is shared, or at a time the calendar is free"),
    ("To-dos with owners", "Checklist items can carry an owner, due date and source (meeting, document) and roll up into a daily list"),
    ("Daily digest", "A morning summary: due today, overdue, new from meetings, notes worth revisiting"),
    ("Agent hand-off", "\"Turn this note into a document\" or \"put this on my calendar\" through the other Daily apps' agents"),
]
VOICE = [
    "\"Note this: the Moodle test server needs a bigger disk.\"",
    "\"Make a checklist for the demo: slides, test accounts, the cost report.\"",
    "\"What's on my list for today?\" (spoken answer, then the list on screen)",
    "\"Remind me about the EIN letter when I'm at my desk tomorrow morning.\"",
    "\"Read me my notes about BuyStock.\"",
]
AGENTS = [
    ("Notes agent (LangGraph)", "Understands the request, picks the note type, files it, answers questions, hands off to other apps", "Creates and edits Fred's own notes; asks before sharing"),
    ("Organizer (daily task)", "Overnight: labels, duplicates, links, summaries, stale notes", "Suggests; applies only safe changes (labels, links)"),
    ("Reminder runner", "Fires reminders at their time or event", "Yes, for Fred's own reminders"),
]
ARCH = """flowchart LR
    F(("Fred<br/>browser or phone")):::user --> CF["CloudFront<br/>React app"]:::svc
    F -. "voice" .-> TR["Transcribe<br/>and Polly"]:::ai
    CF --> API["API Gateway<br/>Cognito sign-in"]:::gov
    API --> AG["Notes agent<br/>LangGraph on Lambda"]:::core
    API --> APP["Notes API<br/>Lambda"]:::core
    AG --> POL{"Policy check"}:::gov --> TOOLS["MCP tools<br/>notes, labels,<br/>reminders, search"]:::svc
    TOOLS --> DDB[("DynamoDB<br/>notes, labels,<br/>reminders")]:::data
    TOOLS --> S3[("S3<br/>images, voice memos")]:::data
    TOOLS --> VEC[("S3 Vectors<br/>note search")]:::data
    AG --> BR["Bedrock"]:::ai
    SCH["EventBridge Scheduler<br/>reminders"]:::svc --> APP
    APP -- "events" --> BUS["daily-suite bus"]:::svc
    AG -- "A2A" --> OTHER["Other Daily agents"]:::ext
    DT["dailytask-dailynotes-<br/>digest"]:::core --> DDB"""
ARCH_PARTS = [
    ("App", "React on S3 and CloudFront, under the private area of the website", "Same sign-in as the Daily Tasks tab"),
    ("API and agent", "API Gateway with a Cognito authorizer; Lambda; LangGraph", "Per use, zero idle cost"),
    ("Notes", "DynamoDB on demand", "Fast lookups by user, label, due date"),
    ("Files", "S3 for images and kept voice memos", "Cheap, encrypted"),
    ("Search", "S3 Vectors with Titan embeddings", "Pennies at this size (Education card 012)"),
    ("Reminders", "EventBridge Scheduler, one schedule per reminder", "Exact times, no polling"),
]
FLOW_TITLE = "A spoken note becomes a to-do and a reminder"
FLOW = """sequenceDiagram
    autonumber
    participant F as Fred
    participant T as Transcribe
    participant A as Notes agent
    participant P as Policy check
    participant D as Notes store
    participant S as Scheduler
    F->>T: speaks, call the bank about the SBA form by Friday
    T-->>A: text
    A->>A: a to-do, due Friday, label Finance
    A->>P: may create a note and a reminder for Fred
    P-->>A: allowed
    A->>D: save the checklist item with its source, voice
    A->>S: reminder Friday 9 a.m.
    A-->>F: saved, I'll remind you Friday at 9 (spoken and on screen)
"""
DATA = [
    ("Note", "Title, body, type (note, checklist, voice memo), color, pinned, archived, labels, links, source (typed, voice, meeting, document)"),
    ("Checklist item", "Text, done, owner, due date, source note"),
    ("Reminder", "Time or event trigger, repeat rule, status"),
    ("Label", "Name, color, rules for auto-labeling"),
    ("Attachment", "Image or kept voice memo in S3, with extracted text"),
    ("Embedding", "One per note chunk in S3 Vectors, for search"),
]
DAILYTASKS = [
    ("digest", "Due today, overdue, new to-dos from meetings and documents", "mac-login, daily"),
    ("organize", "What the organizer changed or suggests (labels, duplicates)", "daily"),
]
CONNECT = [
    ("DailyTasks", "Two daily tasks (above); the Daily Tasks tab shows them"),
    ("DailyCalendar", "A to-do can get a time slot; reminders can follow events (\"before my 2 p.m.\")"),
    ("DailyMeetings", "Action items arrive as checklist notes with owners; meeting prep notes"),
    ("DailyDocuments", "\"Turn this note into a document\"; review requests become to-dos"),
]
GOOGLE_SYNC = [
    "Google Keep's public API is limited to Google Workspace business accounts, so a live two-way sync is not planned.",
    "One-time import from Google Takeout (Keep exports notes as files): notes, labels, checklists and images.",
    "Export of everything to Markdown and JSON at any time.",
]
DECIDE = [
    ("Replace Keep or live next to it", "Import once and switch; or keep both", "Import once and switch, once version 1 is good enough"),
    ("Keep voice memos", "Text only; or the audio too", "Text by default; keep audio only when Fred says \"keep the recording\""),
    ("Sharing with others", "Version 1 single user; or collaborators", "Single user in version 1"),
    ("Phone", "Web app on the phone; or a native app", "Web app (installable) first"),
]
NEXT = [
    "Fred picks Keep, Later or Decide for each use case in card 002.",
    "Requirements and data model cards, then the build (first in the suite build order).",
    "Shared pieces built once here and reused: the voice path, the agent template, the suite sign-in for an app with an API.",
]
SEQ_TITLE = "Asking your notes a question"
SEQ = """sequenceDiagram
    autonumber
    participant F as Fred
    participant A as Notes agent
    participant V as Note search
    participant B as Bedrock
    F->>A: what did I decide about the Moodle server
    A->>V: search Fred's notes
    V-->>A: three notes with dates
    A->>B: answer only from these notes and cite them
    B-->>A: answer with note links
    A-->>F: you planned a bigger disk, from your Dec 26 note
"""
USE_CASES = [
    ("capture", "Capture", [
        ("UC-N01", "Type a note", "Title and text; saved instantly, synced everywhere", "Yes", "Keep"),
        ("UC-N02", "Make a checklist", "Items with check boxes; reorder; check off", "Yes", "Keep"),
        ("UC-N03", "Speak a note", "Speech to text, filed by the agent as note, to-do or reminder", "Partly", "Keep"),
        ("UC-N04", "Add an image", "Photo or screenshot; text in it becomes searchable", "Yes", "Later"),
        ("UC-N05", "Draw", "Sketch in a note", "Yes", "Later"),
        ("UC-N06", "Keep a voice memo", "Audio kept with its transcript, when asked", "Yes", "Decide"),
    ]),
    ("organize", "Organize", [
        ("UC-N07", "Labels, colors, pin, archive", "As in Keep", "Yes", "Keep"),
        ("UC-N08", "Auto-label and link", "The agent suggests labels and links related notes", "No", "Keep"),
        ("UC-N09", "Merge duplicates", "The organizer finds and offers to merge", "No", "Later"),
        ("UC-N10", "Search", "By words, label, color, type", "Yes", "Keep"),
        ("UC-N11", "Ask your notes", "Questions answered from notes, with citations", "No", "Keep"),
    ]),
    ("remind", "Reminders and to-dos", [
        ("UC-N12", "Time reminder", "At a time, with repeats", "Yes", "Keep"),
        ("UC-N13", "Place reminder", "When at a place", "Yes", "Later"),
        ("UC-N14", "Event reminder", "Before or after a calendar event", "No", "Later"),
        ("UC-N15", "To-dos with owners and due dates", "From meetings and documents, rolled into a daily list", "No", "Keep"),
        ("UC-N16", "Daily digest", "Morning tile and iMessage line", "No", "Keep"),
    ]),
    ("share", "Share and move", [
        ("UC-N17", "Share a note", "Collaborators edit together", "Yes", "Later"),
        ("UC-N18", "Note to document", "Hand off to DailyDocuments", "Partly", "Later"),
        ("UC-N19", "To-do to calendar", "Hand off to DailyCalendar for a time slot", "No", "Later"),
        ("UC-N20", "Import from Google Keep", "From a Google Takeout export", "No", "Keep"),
        ("UC-N21", "Export everything", "Markdown and JSON", "No", "Keep"),
    ]),
]
