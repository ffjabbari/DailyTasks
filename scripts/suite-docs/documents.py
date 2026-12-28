NAME, GOOGLE, ICON = "DailyDocuments", "Google Docs", "📄"
TITLE = "DailyDocuments: documents with a writing partner"
HERO = ("Everything Google Docs does (rich documents, comments, suggestions, versions, sharing, templates, export), plus an agent that drafts "
        "from notes and meetings, edits on request, checks facts against sources, summarizes and answers questions about documents, by voice or text.")
SAY = ("DailyDocuments is a superset of what Google Docs does, but an agentic AI version that supports both voice and text, DailyTaskable and "
       "connected to the other Daily apps.")
TILE_001 = "Google Docs' features plus a writing agent that drafts, edits, cites and summarizes; the AWS architecture; daily tasks; connections."
ONE_MINUTE = [
    "Say \"draft a one-page proposal for Bill from my notes and last meeting\" and get a first draft with its sources linked.",
    "Ask for changes in plain words: \"make the second section shorter and friendlier\"; the change is proposed for Fred to accept, never made silently.",
    "Agendas and minutes are created for meetings automatically, in the same format every time.",
    "The morning tile shows documents waiting for Fred's review and comments that need an answer.",
]
GOOGLE_FEATURES = [
    ("Writing", "Rich text: headings, lists, tables, images, links, page setup, outline, word count"),
    ("Together", "Real-time co-editing, comments, mentions, suggestions mode, assign comments"),
    ("History", "Version history, named versions, restore"),
    ("Smart parts", "Smart chips (people, dates, files), templates, building blocks (meeting notes, drafts), voice typing"),
    ("AI", "Gemini in Docs: help me write, summarize, rewrite"),
    ("Files", "Sharing and permissions, offline, export to PDF, Word, Markdown, web page; storage in Drive"),
]
SUPERSET = [
    ("Draft from your own material", "Builds a draft from chosen notes, meetings and documents, with a citation for every borrowed fact"),
    ("Edit by instruction", "Rewrites, shortens, restructures or changes tone, never silently: as a comment with the proposed text or a copy to compare (Wrap), tracked suggestions with our own editor (Own, later)"),
    ("Fact and source check", "Flags sentences that don't match their sources, and numbers that changed since the source"),
    ("Ask the document", "Questions about one document or all of them, answered with citations"),
    ("Living templates", "Agenda, minutes, proposal and status templates the agent fills in"),
    ("Review helper", "Summarizes what changed since Fred last read it and which comments need him"),
    ("Dictate and edit by voice", "Speak paragraphs, then \"replace the last sentence with...\""),
]
VOICE = [
    "\"Draft the minutes for this morning's meeting.\"",
    "\"Summarize this document in five bullets.\"",
    "\"Make the introduction shorter.\"",
    "\"What changed since I last opened it?\"",
    "\"Read me the comments that need me.\"",
]
AGENTS = [
    ("Documents agent (LangGraph)", "Drafts, proposes edits, answers questions, checks facts", "Writes drafts and proposals; Fred accepts changes; asks before sharing"),
    ("Reviewer (daily task)", "Morning: documents waiting, comments for Fred, stale drafts", "Read only"),
    ("Scribe", "Creates agendas and minutes for DailyMeetings and DailyCalendar", "Creates new documents; shares only with Fred's yes"),
]
ARCH = """flowchart LR
    F(("Fred<br/>browser or phone")):::user --> CF["CloudFront<br/>React editor"]:::svc
    F -. "voice" .-> TR["Transcribe<br/>and Polly"]:::ai
    CF --> API["API Gateway<br/>Cognito sign-in"]:::gov
    CF <-. "live edits" .-> WS["API Gateway<br/>WebSocket"]:::svc
    API --> AG["Documents agent<br/>LangGraph on Lambda"]:::core
    API --> APP["Documents API<br/>Lambda"]:::core
    WS --> APP
    AG --> POL{"Policy check"}:::gov --> TOOLS["MCP tools<br/>read, suggest,<br/>comment, export"]:::svc
    TOOLS --> S3[("S3<br/>documents and versions")]:::data
    TOOLS --> DDB[("DynamoDB<br/>metadata, comments,<br/>sharing")]:::data
    TOOLS --> VEC[("S3 Vectors<br/>document search")]:::data
    AG --> BR["Bedrock"]:::ai
    APP -- "events" --> BUS["daily-suite bus"]:::svc
    AG -- "A2A" --> OTHER["Other Daily agents"]:::ext
    DT["dailytask-dailydocuments-<br/>review"]:::core --> DDB"""
ARCH_PARTS = [
    ("Editor", "Version 1: Google Docs itself (Wrap). Later, by configuration: our own editor (Tiptap and Yjs) if it proves better", "Use what works"),
    ("Live editing", "Google Docs in version 1; API Gateway WebSocket with our own editor later", "Nothing to build at first"),
    ("Documents", "In Google Docs (Wrap); DailyDocuments keeps links, versions it has seen, templates and citations in S3", "Fred keeps using Docs"),
    ("Metadata", "DynamoDB: title, owner, sharing, comments, suggestions", "Fast lists and permission checks"),
    ("Search", "S3 Vectors with Titan embeddings", "Ask across all documents"),
    ("Export", "Markdown, PDF and Word from a Lambda", "Leave any time"),
]
FLOW_TITLE = "Drafting from notes and a meeting"
FLOW = """sequenceDiagram
    autonumber
    participant F as Fred
    participant A as Documents agent
    participant N as DailyNotes agent
    participant M as DailyMeetings agent
    participant B as Bedrock
    participant S as Document store
    F->>A: draft a one-page proposal for Bill from my notes and last meeting
    A->>N: A2A, notes labeled SBA
    A->>M: A2A, summary and decisions of the last meeting with Bill
    A->>B: write the draft from these sources and cite them
    B-->>A: draft with citations
    A->>A: check every cited fact appears in its source
    A->>S: save as a new document, version 1
    A-->>F: draft ready, 3 claims need your check
"""
DATA = [
    ("Document", "Title, owner, folder, created, updated, current version, sharing"),
    ("Version", "Content (editor JSON and Markdown) in S3, author, time, name"),
    ("Comment", "Anchor in the text, author, text, replies, resolved"),
    ("Suggestion", "Proposed change, who or which agent made it, accepted or rejected"),
    ("Template", "Agenda, minutes, proposal, status: structure and agent instructions"),
    ("Citation", "Sentence, source item (note, meeting, document), match result"),
]
DAILYTASKS = [
    ("review", "Documents waiting for Fred, comments that mention him, drafts from yesterday", "mac-login, daily"),
]
CONNECT = [
    ("DailyTasks", "One daily task (above)"),
    ("DailyMeetings", "Agendas before, minutes after, with decisions and action items"),
    ("DailyCalendar", "Agenda linked on the event; review time can be booked"),
    ("DailyNotes", "Notes become documents; review requests become to-dos"),
]
GOOGLE_SYNC = [
    "Google Docs and Drive have public APIs: import a Google Doc (as Word or HTML) and export back.",
    "Version 1 imports and exports; live two-way editing with Google Docs is not planned.",
    "Export to Word and PDF keeps documents usable by anyone.",
]
DECIDE = [
    ("Co-editing with others in version 1", "Single user; or real-time co-editing", "Single user first; co-editing later (it is most of the work)"),
    ("Editor", "Google Docs (Wrap); or our own (Own)", "Decided (Dec 27, 2026): Wrap first, Google Docs; our own editor later only if better"),
    ("Storage", "Own S3; or keep files in Google Drive", "Decided: documents stay in Google Drive; DailyDocuments keeps links and an index"),
    ("Sheets and slides", "In scope; or other repos later", "Other repos later (DailySheets, DailySlides) if wanted"),
]
NEXT = [
    "Fred picks Keep, Later or Decide for each use case in card 002.",
    "A spike on the editor and suggestions mode, then requirements and data model; third in the suite build order.",
]
SEQ_TITLE = "Editing by instruction, proposed not imposed"
SEQ = """sequenceDiagram
    autonumber
    participant F as Fred
    participant A as Documents agent
    participant B as Bedrock
    participant S as Document store
    F->>A: make the introduction shorter and friendlier
    A->>S: read the introduction
    A->>B: rewrite it, same facts, half the length
    B-->>A: new text
    A->>A: never-change check, names, numbers, dates
    A->>S: add a comment with the proposed text (Wrap mode)
    A-->>F: proposal ready in the document, accept or reject
"""
USE_CASES = [
    ("write", "Writing", [
        ("UC-D01", "Create and edit a document", "Rich text: headings, lists, tables, links, images", "Yes", "Keep"),
        ("UC-D02", "Templates", "Agenda, minutes, proposal, status", "Yes", "Keep"),
        ("UC-D03", "Voice typing", "Dictate into the document", "Yes", "Keep"),
        ("UC-D04", "Outline and word count", "As in Docs", "Yes", "Later"),
        ("UC-D05", "Smart chips", "People, dates, links to other Daily items", "Yes", "Later"),
    ]),
    ("together", "Working together", [
        ("UC-D06", "Comments", "On a passage, with replies and resolve", "Yes", "Keep"),
        ("UC-D07", "Suggestions mode", "Tracked changes, accept or reject", "Yes", "Keep"),
        ("UC-D08", "Real-time co-editing", "Several people at once", "Yes", "Later"),
        ("UC-D09", "Share with permissions", "View, comment, edit; links", "Yes", "Later"),
        ("UC-D10", "Version history", "Named versions, restore", "Yes", "Keep"),
    ]),
    ("agent", "The agent", [
        ("UC-D11", "Draft from my material", "From notes, meetings and documents, with citations", "Partly", "Keep"),
        ("UC-D12", "Edit by instruction", "Proposed as a comment or a copy (Wrap); tracked suggestions with our own editor (Own, later)", "Partly", "Keep"),
        ("UC-D13", "Fact and source check", "Flags sentences that don't match their sources", "No", "Later"),
        ("UC-D14", "Ask the document or all documents", "Answers with citations", "Partly", "Keep"),
        ("UC-D15", "What changed since I last read it", "Summary of changes and comments for Fred", "No", "Later"),
        ("UC-D16", "Edit by voice", "\"Replace the last sentence with...\"", "No", "Later"),
    ]),
    ("files", "Files and connections", [
        ("UC-D17", "Export", "PDF, Word, Markdown", "Yes", "Keep"),
        ("UC-D18", "Import a Google Doc or Word file", "Converted into a DailyDocuments document", "No", "Keep"),
        ("UC-D19", "Agenda and minutes for meetings", "Created by the scribe for DailyMeetings", "Partly", "Later"),
        ("UC-D20", "Morning review tile", "Documents and comments waiting for Fred", "No", "Keep"),
        ("UC-D21", "Offline", "Edit without a connection, sync later", "Yes", "Later"),
    ]),
]
