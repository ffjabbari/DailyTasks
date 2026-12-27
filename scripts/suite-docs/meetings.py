NAME, GOOGLE, ICON = "DailyMeetings", "Google Meet", "🎥"
TITLE = "DailyMeetings: meetings with an agent in the room"
HERO = ("Everything Google Meet does (video and audio calls, screen sharing, chat, captions, recordings, transcripts), plus an agent that "
        "prepares each meeting, keeps notes and decisions while it runs, answers questions during it, and does the follow-up, by voice or text.")
SAY = ("DailyMeetings is a superset of what Google Meet does, but an agentic AI version that supports both voice and text, DailyTaskable and "
       "connected to the other Daily apps.")
TILE_001 = "Google Meet's features plus a meeting agent that prepares, takes notes, answers questions and follows up; real-time media on AWS; daily tasks; connections."
ONE_MINUTE = [
    "Every meeting from DailyCalendar gets a room; ten minutes before, Fred gets a briefing.",
    "While the meeting runs, the agent transcribes, keeps a live list of decisions and action items, and can answer \"what did Bill say about the timeline?\"",
    "When it ends, minutes go to DailyDocuments, action items to DailyNotes, and follow-up holds to DailyCalendar, for Fred to approve before anything is sent.",
    "The morning tile shows today's meetings and anything still open from yesterday's.",
]
GOOGLE_FEATURES = [
    ("Calls", "Video and audio meetings in the browser and on phones, join by link or dial-in, waiting room and host controls"),
    ("In the meeting", "Screen sharing, chat, reactions, hand raise, polls, Q and A, breakout rooms, backgrounds, noise cancellation"),
    ("Words", "Live captions, translated captions, recordings, transcripts"),
    ("AI", "Gemini: take notes for me, summaries, ask questions about the meeting"),
    ("Around it", "Calendar integration, attendance reports, live streaming"),
]
SUPERSET = [
    ("Briefing before", "Purpose, people, agenda, open to-dos and last time's decisions, ten minutes before"),
    ("Live notes", "Decisions and action items kept as the meeting runs, visible to the host, editable"),
    ("Ask during the meeting", "\"What did we decide about pricing?\" answered from the live transcript, privately to Fred"),
    ("Follow-up done for you", "Minutes, action items with owners, follow-up holds and a draft recap message, all waiting for Fred's OK"),
    ("Across meetings", "\"What did Bill and I agree over the last three meetings?\" answered with citations to transcripts"),
    ("Voice commands", "\"Start recording\", \"share my screen\", \"add an action item for me\""),
    ("Join other meetings", "The agent's notes and follow-up for Zoom or Google Meet calls Fred joins (from recordings or transcripts he provides)"),
]
VOICE = [
    "\"Start my 10 o'clock.\"",
    "\"Add an action item: I'll send the demo link by Friday.\"",
    "\"What did Bill say about the timeline?\" (answered privately to Fred)",
    "\"Wrap up: what did we decide?\"",
    "\"Send the recap.\" (after Fred has reviewed it)",
]
AGENTS = [
    ("Meeting agent (LangGraph)", "Briefings, live notes, questions during and after, follow-up drafts", "Takes notes for Fred; sends nothing to attendees without his yes"),
    ("Transcriber", "Live transcript from each attendee's audio stream", "Yes, when the meeting allows it and everyone is told"),
    ("Follow-up (daily task)", "Morning: today's meetings, open action items from past meetings", "Read only"),
]
ARCH = """flowchart LR
    F(("Fred and guests<br/>browsers")):::user --> CF["CloudFront<br/>React meeting app"]:::svc
    CF --> API["API Gateway<br/>Cognito for Fred,<br/>join links for guests"]:::gov
    API --> APP["Meetings API<br/>Lambda"]:::core
    APP --> CH["Amazon Chime SDK<br/>meetings, audio,<br/>video, screen share"]:::svc
    F <-. "media" .-> CH
    CH --> REC["Media capture<br/>to S3"]:::svc
    CH -. "audio" .-> TR["Transcribe<br/>streaming"]:::ai
    TR --> AG["Meeting agent<br/>LangGraph on Lambda"]:::core
    AG --> POL{"Policy check"}:::gov --> TOOLS["MCP tools<br/>notes, decisions,<br/>actions, recap"]:::svc
    TOOLS --> DDB[("DynamoDB<br/>meetings, transcripts,<br/>actions")]:::data
    REC --> S3[("S3<br/>recordings")]:::data
    AG --> BR["Bedrock"]:::ai
    APP -- "events" --> BUS["daily-suite bus"]:::svc
    AG -- "A2A" --> OTHER["Other Daily agents"]:::ext
    DT["dailytask-dailymeetings-<br/>today"]:::core --> DDB"""
ARCH_PARTS = [
    ("Real-time media", "Amazon Chime SDK (meetings, audio, video, screen share, chat) in the browser", "Built for this, billed per attendee-minute; building our own media servers is not worth it"),
    ("Recording", "Chime SDK media capture to S3, only when started and announced", "Recordings only with consent"),
    ("Transcripts", "Amazon Transcribe streaming on the meeting audio, with speaker labels", "Live notes and questions need text"),
    ("Agent", "LangGraph on Lambda, Bedrock; reads the transcript as it grows", "Same agent template as the other Daily apps"),
    ("Guests", "Join links with a short-lived token; no account needed", "People outside the suite can join"),
    ("Data", "DynamoDB for meetings, decisions and actions; S3 for recordings and transcripts", "Per use; retention set by Fred"),
]
FLOW_TITLE = "One meeting, start to finish"
FLOW = """sequenceDiagram
    autonumber
    participant C as DailyCalendar
    participant M as Meeting agent
    participant H as Chime SDK
    participant T as Transcribe
    participant F as Fred
    C->>M: starting in 10 minutes
    M-->>F: briefing, agenda, open to-dos, last decisions
    F->>H: start the meeting, guests join
    H->>T: audio streams
    T-->>M: transcript with speakers
    M->>M: live decisions and action items
    F->>M: what did Bill say about the timeline
    M-->>F: private answer with the quote and time
    F->>H: ends the meeting
    M-->>F: minutes, 4 action items, recap draft. Approve
"""
DATA = [
    ("Meeting", "Calendar event link, room, host, start, end, attendees, recording on or off, retention"),
    ("Transcript", "Segments with speaker, time and text; stored in S3 with an index in DynamoDB"),
    ("Decision", "Text, time, who decided, source segment"),
    ("Action item", "Text, owner, due date, source segment; becomes a DailyNotes to-do"),
    ("Recording", "Audio and video in S3, only when started; deleted after the retention period"),
    ("Summary", "Minutes and recap draft, sent to DailyDocuments"),
]
DAILYTASKS = [
    ("today", "Today's meetings with their agendas, and open action items from past meetings", "mac-login, daily"),
]
CONNECT = [
    ("DailyTasks", "One daily task (above)"),
    ("DailyCalendar", "A room for each event; \"starting soon\" opens it and triggers the briefing"),
    ("DailyDocuments", "Agenda before, minutes after"),
    ("DailyNotes", "Action items as checklist to-dos with owners and due dates"),
]
GOOGLE_SYNC = [
    "Fred will keep joining other people's Google Meet and Zoom calls. Version 1 can add the agent's value after the fact from a transcript or recording he provides.",
    "Google Meet's REST API can return transcripts and recordings of meetings Fred hosts in Google Workspace; to check for his account type.",
    "DailyMeetings rooms are for meetings Fred hosts; guests need only a browser.",
]
DECIDE = [
    ("Build our own rooms or start with other people's calls", "Chime SDK rooms; or only after-the-fact notes for Zoom and Meet; or both", "After-the-fact notes first (small, useful), then Chime SDK rooms"),
    ("Recording", "Never; on request; always", "On request, announced to everyone, with a retention period"),
    ("Live answers to Fred during a meeting", "Version 1 or later", "Later: start with the transcript and the wrap-up"),
    ("Guests' consent", "Notice on join; notice plus a click", "Notice plus a click when transcription or recording is on"),
]
NEXT = [
    "Fred picks Keep, Later or Decide for each use case in card 002.",
    "Price check of the Chime SDK and Transcribe streaming per meeting-hour, then requirements; fourth in the suite build order.",
    "Legal note: recording and transcribing other people needs their consent; Missouri is a one-party-consent state, but guests may be elsewhere, so the design asks everyone.",
]
SEQ_TITLE = "Notes for a call Fred joined elsewhere"
SEQ = """sequenceDiagram
    autonumber
    participant F as Fred
    participant M as Meeting agent
    participant T as Transcribe
    participant N as DailyNotes agent
    participant D as DailyDocuments agent
    F->>M: here is the recording of today's Zoom call with Bill
    M->>T: transcribe with speaker labels
    T-->>M: transcript
    M->>M: decisions, action items, summary
    M->>D: A2A, minutes document
    M->>N: A2A, action items as to-dos
    M-->>F: minutes and 3 to-dos ready
"""
USE_CASES = [
    ("call", "The call", [
        ("UC-M01", "Start or join a meeting", "From the calendar event or a link, in the browser", "Yes", "Later"),
        ("UC-M02", "Audio and video", "Camera, microphone, mute, speaker view and grid", "Yes", "Later"),
        ("UC-M03", "Screen sharing", "Share a screen or a window", "Yes", "Later"),
        ("UC-M04", "Chat and reactions", "In-meeting chat, hand raise, reactions", "Yes", "Later"),
        ("UC-M05", "Host controls", "Waiting room, mute others, remove", "Yes", "Later"),
        ("UC-M06", "Guests without accounts", "Join by link", "Yes", "Later"),
        ("UC-M07", "Breakout rooms, polls, Q and A", "As in Meet", "Yes", "Later"),
    ]),
    ("words", "Words", [
        ("UC-M08", "Live captions", "From Transcribe streaming", "Yes", "Later"),
        ("UC-M09", "Recording", "On request, announced, kept for a set time", "Yes", "Decide"),
        ("UC-M10", "Transcript", "With speakers and times", "Yes", "Keep"),
        ("UC-M11", "Notes from an outside call", "From a recording or transcript Fred provides (Zoom, Meet)", "No", "Keep"),
    ]),
    ("agent", "The agent", [
        ("UC-M12", "Briefing before", "Agenda, people, open to-dos, last decisions", "No", "Later"),
        ("UC-M13", "Decisions and action items", "Pulled from the transcript, with owners and due dates", "Partly", "Keep"),
        ("UC-M14", "Ask during the meeting", "Private answers to Fred from the live transcript", "Partly", "Later"),
        ("UC-M15", "Ask across meetings", "Answers with citations to transcripts", "No", "Keep"),
        ("UC-M16", "Follow-up package", "Minutes, to-dos, holds and a recap draft, for approval", "Partly", "Keep"),
        ("UC-M17", "Voice commands in the meeting", "\"Start recording\", \"add an action item\"", "No", "Later"),
    ]),
    ("connect", "Connections", [
        ("UC-M18", "Room per calendar event", "Created by DailyCalendar's agent", "Yes", "Later"),
        ("UC-M19", "Minutes to DailyDocuments", "Same format every time", "No", "Keep"),
        ("UC-M20", "Action items to DailyNotes", "As checklist to-dos", "No", "Keep"),
        ("UC-M21", "Morning tile", "Today's meetings and open action items", "No", "Keep"),
    ]),
]
