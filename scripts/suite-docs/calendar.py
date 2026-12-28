NAME, GOOGLE, ICON = "DailyCalendar", "Google Calendar", "📅"
TITLE = "DailyCalendar: a calendar that schedules for you"
HERO = ("Everything Google Calendar does (events, calendars, invitations, reminders, time zones, booking pages, focus time), plus an agent "
        "that finds times, books and moves meetings, protects focus time, prepares Fred for each meeting, and answers \"what's my day like?\", by voice or text.")
SAY = ("DailyCalendar is a superset of what Google Calendar does, but an agentic AI version that supports both voice and text, DailyTaskable and "
       "connected to the other Daily apps.")
TILE_001 = "Google Calendar's features plus a scheduling agent that finds times, books, protects focus and briefs Fred; the AWS architecture; daily tasks; connections."
ONE_MINUTE = [
    "Say \"find an hour with Bill next week\" and the agent proposes times that fit both calendars, Fred's working hours and his focus time.",
    "Every event can come with a DailyMeetings room, an agenda in DailyDocuments and prep notes from DailyNotes.",
    "Ten minutes before a meeting, a short briefing: who, why, the agenda, and what was promised last time.",
    "The morning tile shows today's schedule, conflicts, and free blocks worth protecting.",
]
GOOGLE_FEATURES = [
    ("Events", "One-time and repeating events, all-day events, location, description, attachments, colors"),
    ("Calendars", "Several calendars, shared calendars, subscribed calendars (ICS), holidays"),
    ("People", "Invitations and RSVPs, guest permissions, find a time across people, rooms and resources"),
    ("Time", "Time zones, world clock, working hours and location, focus time, out of office"),
    ("Booking", "Appointment schedules (booking pages) that others book into"),
    ("Reminders", "Notifications by app and email, default reminders per calendar"),
    ("Elsewhere", "Meet links on events, events from Gmail, tasks on the calendar, web and phone apps, search"),
]
SUPERSET = [
    ("Scheduling by conversation", "\"Move my 3 o'clock to tomorrow and tell Bill\" finds a slot, updates the event and drafts the message for Fred's OK"),
    ("Negotiating times", "Proposes three times that fit everyone's free or busy, Fred's preferences and travel time, and re-plans when someone declines"),
    ("Protecting focus", "Keeps focus blocks, defends them from new invites by offering other times, and reports what got squeezed"),
    ("Meeting briefings", "Before each meeting: purpose, people, agenda, open to-dos and last meeting's decisions, spoken or on screen"),
    ("Day planning", "Each morning: time-boxes to-dos from DailyNotes into free blocks, if Fred agrees"),
    ("Smart conflicts", "Spots double bookings, back-to-back runs without breaks, and meetings without an agenda"),
    ("Follow-ups", "After a meeting, holds time for its action items"),
]
VOICE = [
    "\"What's my day like?\"",
    "\"Book 30 minutes with Bill next week about the SBA demo.\"",
    "\"Block two hours tomorrow morning for the Education build.\"",
    "\"Move everything after 3 p.m. to Thursday.\"",
    "\"When am I free this week for an hour?\"",
]
AGENTS = [
    ("Calendar agent (LangGraph)", "Understands requests, finds times, books and moves events, answers questions", "Changes Fred's own calendar; asks before inviting or messaging others"),
    ("Planner (daily task)", "Morning: today's plan, conflicts, focus blocks, time-boxing suggestions", "Suggests; books only with Fred's yes or a rule he set"),
    ("Briefer", "Builds the pre-meeting briefing from the event, notes, documents and past meetings", "Yes (read only)"),
]
ARCH = """flowchart LR
    F(("Fred<br/>browser or phone")):::user --> CF["CloudFront<br/>React app"]:::svc
    F -. "voice" .-> TR["Transcribe<br/>and Polly"]:::ai
    CF --> API["API Gateway<br/>Cognito sign-in"]:::gov
    API --> AG["Calendar agent<br/>LangGraph on Lambda"]:::core
    API --> APP["Calendar API<br/>Lambda"]:::core
    AG --> POL{"Policy check"}:::gov --> TOOLS["MCP tools<br/>events, free or busy,<br/>find time, booking"]:::svc
    TOOLS --> DDB[("DynamoDB<br/>calendars, events,<br/>attendees")]:::data
    APP --> SES["SES<br/>invitations, ICS"]:::svc
    GS["Google Calendar<br/>sync, optional"]:::ext <--> APP
    AG --> BR["Bedrock"]:::ai
    SCH["EventBridge Scheduler<br/>reminders, starting soon"]:::svc --> APP
    APP -- "events" --> BUS["daily-suite bus"]:::svc
    AG -- "A2A" --> OTHER["Other Daily agents"]:::ext
    DT["dailytask-dailycalendar-<br/>today"]:::core --> DDB"""
ARCH_PARTS = [
    ("App", "React on S3 and CloudFront, under the private area of the website; day, week, month and agenda views", "Same sign-in as the suite"),
    ("Events", "In Google Calendar (Wrap); DailyCalendar keeps a synced copy and index in DynamoDB, repeat rules in the RFC 5545 standard", "One view across vendors"),
    ("Invitations", "Amazon SES sending standard calendar invitations (ICS) by email", "Works with people on any calendar"),
    ("Reminders", "EventBridge Scheduler; \"starting soon\" events to the suite", "Exact times, no polling"),
    ("Sync", "Google Calendar API, two-way, optional", "Fred can keep using Google while version 1 grows"),
    ("Booking pages", "A public page per booking type, writes into DailyCalendar", "Later; needs anti-abuse care"),
]
FLOW_TITLE = "Booking a meeting by voice"
FLOW = """sequenceDiagram
    autonumber
    participant F as Fred
    participant A as Calendar agent
    participant C as Calendar store
    participant M as DailyMeetings agent
    participant S as SES
    F->>A: book 30 minutes with Bill next week about the SBA demo
    A->>C: Fred's free or busy, focus time, working hours
    A-->>F: Tuesday 10, Wednesday 2, Thursday 11. Which one
    F->>A: Tuesday
    A->>M: A2A, create a room for this event
    M-->>A: room link
    A->>C: save the event with the room link
    A-->>F: invite to Bill ready. Send it
    F->>A: yes
    A->>S: send the invitation (ICS)
"""
DATA = [
    ("Calendar", "Name, color, owner, time zone, sharing, source (own, Google, subscribed)"),
    ("Event", "Title, start, end, time zone, all-day, repeat rule and exceptions, location, description, attachments, room link"),
    ("Attendee", "Email, name, response, optional or required"),
    ("Preferences", "Working hours, focus blocks, meeting length defaults, buffer between meetings"),
    ("Reminder", "Minutes before, method"),
    ("Booking type", "Length, availability window, questions, limits (later)"),
]
DAILYTASKS = [
    ("today", "Today's events, conflicts, first meeting, free blocks", "mac-login, daily"),
    ("week-ahead", "Busy hours per day next week, meetings without agendas", "daily, Mondays only (weekdays_only plus a day check)"),
]
CONNECT = [
    ("DailyTasks", "Two daily tasks (above)"),
    ("DailyMeetings", "A room for each event that needs one; \"starting soon\" opens it"),
    ("DailyDocuments", "An agenda document per meeting, linked on the event"),
    ("DailyNotes", "To-dos get time slots; prep notes and follow-ups link to events"),
]
GOOGLE_SYNC = [
    "Google Calendar has a full public API, so two-way sync is possible: DailyCalendar can show and edit Fred's Google events.",
    "Version 1 can start as an agent on top of Google Calendar (sync on) and later become the main calendar (sync off) when Fred chooses.",
    "Standard invitations (ICS) mean people on Google, Outlook or Apple calendars can accept DailyCalendar invites.",
]
DECIDE = [
    ("Own calendar or layer on Google", "Own store only; Google sync; both", "Decided by Fred (Dec 27, 2026): both. DailyCalendar's own store, and an extension of Google Calendar with two-way sync"),
    ("Sending invitations", "From DailyCalendar by SES; or through Google", "SES with standard ICS once a sending domain is verified"),
    ("Booking pages", "Version 1 or later", "Later: public forms need spam and abuse protection"),
    ("Rooms and resources", "Needed or not", "Not needed for one person"),
]
NEXT = [
    "Fred picks Keep, Later or Decide for each use case in card 002.",
    "Requirements and data model cards (repeat rules and time zones need care), then the build, second in the suite order.",
]
SEQ_TITLE = "The morning plan"
SEQ = """sequenceDiagram
    autonumber
    participant T as DailyTask runner
    participant P as Planner task
    participant C as Calendar store
    participant N as DailyNotes agent
    participant F as Fred
    T->>P: dailytask/1 event, mac-login
    P->>C: today's events and free blocks
    P->>N: A2A, to-dos due today
    P->>P: conflicts, focus blocks, time-box suggestions
    P-->>T: table of today, warn on a conflict
    T-->>F: tile and iMessage, 4 meetings, 1 conflict at 2 p.m.
"""
USE_CASES = [
    ("events", "Events and calendars", [
        ("UC-C01", "Create, edit, delete an event", "Title, time, place, notes, color", "Yes", "Keep"),
        ("UC-C02", "Repeating events", "Daily, weekly, monthly rules, with exceptions", "Yes", "Keep"),
        ("UC-C03", "Several calendars", "Own calendars with colors, show or hide", "Yes", "Keep"),
        ("UC-C04", "Views", "Day, week, month, agenda; on phone and desktop", "Yes", "Keep"),
        ("UC-C05", "Time zones", "Event time zones, travel, world clock", "Yes", "Keep"),
        ("UC-C06", "Subscribe to a calendar", "Holidays and public ICS feeds", "Yes", "Later"),
        ("UC-C07", "Search events", "By words, people, dates", "Yes", "Keep"),
    ]),
    ("people", "People and invitations", [
        ("UC-C08", "Invite people", "Standard invitations by email; RSVPs come back", "Yes", "Decide"),
        ("UC-C09", "Find a time", "Across attendees' free or busy", "Yes", "Later"),
        ("UC-C10", "Booking pages", "Others book into Fred's free time", "Yes", "Later"),
        ("UC-C11", "Rooms and resources", "Book rooms and equipment", "Yes", "Later"),
        ("UC-C12", "Shared calendars", "Others see or edit a calendar", "Yes", "Later"),
    ]),
    ("agent", "The agent", [
        ("UC-C13", "Schedule by voice or text", "\"Book 30 minutes with Bill next week\"", "No", "Keep"),
        ("UC-C14", "Move and cancel by conversation", "\"Move my 3 o'clock to tomorrow\"", "No", "Keep"),
        ("UC-C15", "What's my day", "Spoken and on-screen summary", "Partly", "Keep"),
        ("UC-C16", "Protect focus time", "Keeps focus blocks and offers other times", "Partly", "Later"),
        ("UC-C17", "Meeting briefing", "Before each meeting, from notes, documents and past meetings", "No", "Later"),
        ("UC-C18", "Time-box to-dos", "Puts DailyNotes to-dos into free blocks with Fred's OK", "No", "Later"),
        ("UC-C19", "Morning tile", "Today, conflicts, free blocks on the Daily Tasks tab", "No", "Keep"),
    ]),
    ("sync", "Connections", [
        ("UC-C20", "Google Calendar sync", "Two-way sync of Fred's Google calendar", "No", "Keep"),
        ("UC-C21", "Room per meeting", "DailyMeetings room link on the event", "Partly", "Later"),
        ("UC-C22", "Agenda per meeting", "DailyDocuments agenda linked on the event", "No", "Later"),
        ("UC-C23", "Reminders", "Before events, by notification and iMessage", "Yes", "Keep"),
    ]),
]
