HERO = ("DailyTasks, DailyCalendar, DailyNotes, DailyDocuments and DailyMeetings are separate repos and separate apps, but one family: one "
        "sign-in, one event bus, agents that ask each other for help, and one morning view on the Daily Tasks tab.")

WHY = [
    "Each app stands alone and can be built, tested and taken down on its own. Each repo name says what goes in it.",
    "Together they cover what Google Calendar, Keep, Docs and Meet do, plus agents that act for Fred by voice or text.",
    "The value is in the connections: a meeting booked in DailyCalendar gets a room in DailyMeetings, an agenda in DailyDocuments, and its "
    "action items in DailyNotes, without Fred copying anything.",
    "Every app is DailyTaskable: its morning summary appears as a tile on the Daily Tasks tab (standard dailytask/1).",
]

MAP = """flowchart LR
    FRED(("Fred<br/>voice or text")):::user --> SIGN{"One sign-in<br/>Cognito with MFA"}:::gov
    SIGN --> CAL["DailyCalendar<br/>agent"]:::core
    SIGN --> NOTE["DailyNotes<br/>agent"]:::core
    SIGN --> DOC["DailyDocuments<br/>agent"]:::core
    SIGN --> MEET["DailyMeetings<br/>agent"]:::core
    CAL & NOTE & DOC & MEET <-->|A2A| DIR["Agent directory<br/>Agent Cards"]:::svc
    CAL & NOTE & DOC & MEET -- "events" --> BUS["daily-suite<br/>EventBridge bus"]:::svc
    BUS --> CAL & NOTE & DOC & MEET
    CAL & NOTE & DOC & MEET -- "manifests" --> REG[("DailyTasks<br/>registry")]:::data
    REG --> RUN["DailyTask runner"]:::core --> TAB["Daily Tasks tab"]:::core
    CAL & NOTE & DOC & MEET --> SRCH[("Suite search<br/>S3 Vectors")]:::data"""

SHARED = [
    ("One sign-in", "The Cognito user pool that already protects Docs2 and the Daily Tasks tab, with MFA. Each app's API checks the same token.", "One login for everything, nothing new to secure"),
    ("Event bus", "One EventBridge bus, daily-suite, in work2. Apps publish what happened and subscribe to what they care about.", "Apps stay loosely joined: one can be down without breaking the others"),
    ("Agents", "Each app has a LangGraph agent on Lambda that publishes an A2A Agent Card. Agents ask each other through A2A, signed with IAM.", "\"Put this on my calendar\" from inside DailyNotes just works"),
    ("Tools", "MCP tools per app (calendar.find_time, notes.create, docs.draft, meetings.start) behind each app's policy check.", "Agents act only through checked, logged tools"),
    ("Voice", "Amazon Transcribe and Polly, the pattern from Education card 015: browser to Transcribe with a short-lived URL.", "Same voice everywhere; no audio stored by default"),
    ("Search", "Each app indexes its own items in S3 Vectors under its own prefix; a suite search asks all of them.", "\"What did we decide about the budget?\" across notes, docs and meetings"),
    ("Morning view", "Each app's daily tasks in the DailyTasks registry; tiles on the Daily Tasks tab and the morning iMessage.", "One place to start the day"),
    ("Look and feel", "One React style (navy and white) and one top bar that switches between apps.", "It feels like one product"),
]

EVENTS = [
    ("calendar.event.created / updated / cancelled", "DailyCalendar", "DailyMeetings (create or move the room), DailyDocuments (agenda), DailyNotes (prep note)"),
    ("calendar.event.starting", "DailyCalendar (10 minutes before)", "DailyMeetings (open the room), the agent (spoken briefing)"),
    ("meeting.ended", "DailyMeetings", "DailyNotes (action items), DailyDocuments (minutes), DailyCalendar (follow-up holds)"),
    ("meeting.transcript.ready", "DailyMeetings", "DailyDocuments, suite search"),
    ("note.created / note.reminder.due", "DailyNotes", "DailyCalendar (time-boxing a to-do), the agent (reminder)"),
    ("document.shared / comment.added", "DailyDocuments", "DailyNotes (review to-do), DailyCalendar (review time)"),
    ("dailytask.run.finished", "DailyTasks", "Any app that wants yesterday's state"),
]

MEETING = """sequenceDiagram
    autonumber
    participant F as Fred
    participant C as DailyCalendar
    participant M as DailyMeetings
    participant D as DailyDocuments
    participant N as DailyNotes
    participant T as DailyTasks
    F->>C: by voice, book 30 minutes with Bill next week about the SBA demo
    C->>C: find a time that fits both calendars and Fred's focus time
    C->>M: A2A, create a room for the event
    C->>D: A2A, draft an agenda from the last notes about Bill
    C-->>F: Tuesday 10 a.m. booked, invite sent, agenda attached
    T->>C: morning run, today's events
    T-->>F: tile and iMessage, SBA demo with Bill at 10
    M->>F: 10 minutes before, briefing with the agenda
    F->>M: holds the meeting, the agent transcribes and takes notes
    M->>N: meeting ended, action items become checklist notes with owners
    M->>D: minutes document with decisions and links
    N->>C: follow-up to-do gets a time slot
"""

A2A = [
    "Each agent's Agent Card lists its skills, for example DailyCalendar: find_time, book_event, todays_agenda; DailyNotes: capture, search, make_checklist.",
    "An agent asks another only through its skills, never by reading the other app's tables.",
    "Every A2A call carries who it is for (Fred's user ID) and is checked by the receiving app's policy check, deny by default.",
    "Actions that send something to other people (invites, shared documents, messages) need Fred's confirmation, by voice or a tap, unless he has set a rule that allows it.",
]

OWNER = [
    ("Events, calendars, availability, booking pages", "DailyCalendar", "Read free or busy and today's agenda through its agent"),
    ("Notes, checklists, labels, reminders, voice memos", "DailyNotes", "Create notes and to-dos through its agent"),
    ("Documents, comments, versions, sharing", "DailyDocuments", "Create drafts and read shared documents through its agent"),
    ("Rooms, recordings, transcripts, meeting notes", "DailyMeetings", "Read transcripts and summaries through its agent"),
    ("Daily runs and their results", "DailyTasks", "Read the latest run"),
]

RULES = [
    "One repo per app, named DailyXxx; the name says what goes in it.",
    "Everything on AWS by Terraform, tagged costaware:system = the app; a protected data stack and compute stacks that can go down.",
    "DailyTaskable from day one: at least one daily task, listed in the DailyTasks registry with the dailytaskable module.",
    "One sign-in (the shared Cognito pool with MFA); no app has its own passwords.",
    "Every action works by voice and by text, through the app's agent and its policy check.",
    "Agents talk through A2A skills and the event bus, never through each other's data.",
    "Things that reach other people need Fred's yes unless a rule he set allows it.",
    "Private data stays private: no account IDs, emails or personal content in public repos or pages.",
    "Real AWS in tests, made-up data until Fred chooses to use his own.",
]

ORDER = [
    ("1", "DailyNotes", "The smallest app and useful alone; voice capture proves the shared voice and agent pieces; other apps put to-dos in it"),
    ("2", "DailyDocuments", "Notes become documents; agendas and minutes need it; Google Docs and Drive connector"),
    ("3", "DailyCalendar", "The hub for time: most integration events start here, so the events are designed first (card 004) and built when it arrives"),
    ("4", "DailyMeetings", "Starts from uploaded recordings and transcripts (phase 1); its own rooms later, since live audio and video cost per minute"),
]

COST = [
    "All apps follow the cost routine: per-use services, compute stacks down at night, data stacks protected.",
    "Idle cost for the whole suite should stay under a few dollars a month (storage, the toll-free number, Route 53).",
    "Per use: Bedrock tokens, Transcribe and Polly by the second and character, and for DailyMeetings, real-time media by the attendee-minute.",
    "Each app's card 001 has its own cost notes; real numbers come from the AWS Price List before each build.",
]
