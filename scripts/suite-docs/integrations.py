"""Every integration use case in the Daily suite, as events. One list; each app's card 004 shows its own rows and the full catalog."""

APPS = {"Notes": "DailyNotes", "Documents": "DailyDocuments", "Calendar": "DailyCalendar", "Meetings": "DailyMeetings", "Tasks": "DailyTasks"}

# (id, source app, feature used, event, target apps, what it creates or changes there, outside system, phase)
ROWS = [
    # DailyNotes
    ("IU-01", "Notes", "Add a to-do with a due date", "note.todo.created", "Calendar", "A suggested time block on or before the due day (a hold Fred can accept)", "Google Calendar (the hold, when accepted)", "P1"),
    ("IU-02", "Notes", "Write \"meet Bill Tuesday at 10\" in a note", "note.meeting.detected", "Calendar", "A draft event for Fred's OK", "Google Calendar (after OK)", "P1"),
    ("IU-03", "Notes", "\"Turn this note into a document\"", "note.promote.requested", "Documents", "A new document from the note, linked both ways", "Google Docs copy, if Fred asks", "P1"),
    ("IU-04", "Notes", "Label a note agenda for an event", "note.agenda.item.added", "Documents", "An item added to that meeting's agenda document", "None", "P1"),
    ("IU-05", "Notes", "Check off a to-do that came from a meeting", "note.todo.completed", "Documents, Meetings", "The action item marked done in the minutes and the meeting record", "None", "P1"),
    ("IU-06", "Notes", "Set a reminder", "note.reminder.created", "Calendar", "The reminder shown on the day view", "None", "P2"),
    ("IU-07", "Notes", "Save any note", "note.created / note.updated", "Suite search", "Indexed so every app's agent can find it", "None", "P1"),
    ("IU-08", "Notes", "Morning digest task", "dailytask/1 result", "Tasks", "The DailyNotes tile and iMessage line", "None", "P1"),
    # DailyDocuments
    ("IU-10", "Documents", "A comment assigned to Fred", "document.comment.assigned", "Notes", "A review to-do linked to the comment", "Google Docs comments, when the document is linked", "P1"),
    ("IU-11", "Documents", "Create an agenda from the template", "document.agenda.created", "Calendar, Meetings", "Agenda link on the event; the meeting briefing uses it", "Google Calendar event description", "P1"),
    ("IU-12", "Documents", "Approve meeting minutes", "document.minutes.approved", "Notes, Calendar", "To-dos for action items not yet created; follow-up holds", "None", "P1"),
    ("IU-13", "Documents", "Edit a linked document in Google Docs", "document.updated (from Google)", "Documents", "A new version pulled in, with who changed it", "Google Drive change notification", "P1"),
    ("IU-14", "Documents", "Ask for review by a date", "document.review.requested", "Calendar", "A suggested review block before the date", "None", "P2"),
    ("IU-15", "Documents", "Write \"Decision:\" in a document", "document.decision.recorded", "Notes, Suite search", "A decision note with the link; findable from any app", "None", "P2"),
    ("IU-16", "Documents", "Export to Word", "document.exported", "None", "A Word copy in OneDrive", "Microsoft OneDrive", "P2"),
    ("IU-17", "Documents", "Morning review task", "dailytask/1 result", "Tasks", "The DailyDocuments tile", "None", "P1"),
    # DailyCalendar
    ("IU-20", "Calendar", "Create a meeting event", "calendar.event.created", "Documents", "An agenda draft from the template and past notes with those people", "None", "P1"),
    ("IU-21", "Calendar", "Create a meeting event", "calendar.event.created", "Notes", "A prep note: open to-dos and last decisions with those people", "None", "P1"),
    ("IU-22", "Calendar", "Create a meeting event", "calendar.event.created", "Meetings", "A meeting record, and a room when DailyMeetings rooms exist", "Zoom, Meet or Teams link kept if the event has one", "P2"),
    ("IU-23", "Calendar", "Move or cancel an event", "calendar.event.updated / cancelled", "Documents, Notes, Meetings", "Agenda date, prep note and meeting record follow the change", "Google Calendar", "P1"),
    ("IU-24", "Calendar", "An event changes in Google Calendar", "calendar.event.* (from Google)", "Calendar, then IU-20 to IU-23", "The change mirrored here, then the same chain as above", "Google Calendar push notification", "P1"),
    ("IU-25", "Calendar", "An event is 10 minutes away", "calendar.event.starting", "Meetings, Notes", "The briefing (agenda, prep note, open to-dos) as a notification and iMessage", "None", "P1"),
    ("IU-26", "Calendar", "A focus block starts", "calendar.focus.started", "Notes", "The to-dos best done in that block, shown first", "None", "P2"),
    ("IU-27", "Calendar", "An event changes in Outlook or iCloud", "calendar.event.* (from Microsoft or Apple)", "Calendar, then IU-20 to IU-23", "Mirrored, then the same chain", "Microsoft Graph, iCloud CalDAV", "P2"),
    ("IU-28", "Calendar", "An invitation arrives by email", "calendar.invite.received", "Calendar, Notes", "A tentative event and a to-do to reply", "Email (SES inbound)", "P3"),
    ("IU-29", "Calendar", "Morning today and week-ahead tasks", "dailytask/1 result", "Tasks", "The DailyCalendar tiles", "None", "P1"),
    # DailyMeetings
    ("IU-30", "Meetings", "Upload a recording or transcript of a call", "meeting.transcript.ready", "Documents, Notes, Suite search", "A minutes draft; action items as to-dos; the transcript searchable", "Zoom, Meet or Teams files Fred saves", "P1"),
    ("IU-31", "Meetings", "An action item for someone else", "meeting.action.assigned", "Notes", "A waiting-on to-do with the owner and due date", "None", "P1"),
    ("IU-32", "Meetings", "The meeting ends", "meeting.ended", "Calendar", "The event marked held, the minutes link added, follow-up holds suggested", "Google Calendar event description", "P2"),
    ("IU-33", "Meetings", "A decision is made", "meeting.decision.recorded", "Documents, Suite search", "A line in the decision log document", "None", "P2"),
    ("IU-34", "Meetings", "\"Let's meet again in two weeks\"", "meeting.followup.requested", "Calendar", "A draft follow-up event for Fred's OK", "Google Calendar (after OK)", "P2"),
    ("IU-35", "Meetings", "A Zoom cloud recording finishes", "meeting.transcript.ready (from Zoom)", "Meetings, then IU-30", "The recording fetched automatically", "Zoom webhook (paid Zoom plan)", "P3"),
    ("IU-36", "Meetings", "Morning today task", "dailytask/1 result", "Tasks", "The DailyMeetings tile", "None", "P2"),
    # DailyTasks
    ("IU-40", "Tasks", "A task warns (for example costs past 80%)", "dailytask.task.warn", "Notes", "A to-do to look at it, linked to the tile", "None", "P1"),
    ("IU-41", "Tasks", "The morning run finishes", "dailytask.run.finished", "Calendar", "The planner uses the results in its morning plan", "None", "P2"),
    # Imports
    ("IU-50", "Notes", "Import Google Keep", "import.finished", "Notes, Suite search", "Notes, labels and checklists from a Google Takeout export", "Google Takeout file", "P1"),
    ("IU-51", "Documents", "Import a Google Doc or Word file", "document.imported", "Documents, Suite search", "A DailyDocuments document, linked to the original", "Google Drive, OneDrive", "P1"),
    ("IU-52", "Notes", "Import OneNote pages", "import.finished", "Notes", "Notes from OneNote sections", "Microsoft Graph OneNote", "P3"),
]

ENVELOPE = """{
  "spec": "daily-event/1",
  "id": "evt-2026-12-27-7f3c",             unique; a repeat with the same id is ignored
  "type": "calendar.event.created",
  "source": "dailycalendar",
  "time": "2026-12-27T15:04:10Z",
  "user": "fred",                           whose data this is
  "subject": "dailycalendar:event:ev-91a2", the item the event is about
  "origin": "google",                       suite, google, microsoft, apple, zoom, or import
  "correlation_id": "corr-55d0",            the same for every event in one chain
  "causation_id": "evt-2026-12-27-7f2a",    the event that caused this one
  "data": { }                               small; a link to fetch more, never a copy of private content
}"""

RULES = [
    "Every change in a Daily app sends one event to the daily-suite bus. Apps subscribe only to what they need (an EventBridge rule per subscription).",
    "Each item has one owner app. Other apps keep a link to it (subject), never a copy that can drift.",
    "No echo loops: a change that came from Google is never sent back to Google; a chain stops after 5 steps (causation_id).",
    "Each event is handled once: the receiving app records the event id before acting (a DynamoDB conditional write).",
    "Things that reach other people (invitations, shared documents, messages) are created as drafts for Fred's OK unless a rule he set allows them.",
    "Every event and what it created are visible in the item's history (\"created from your note on Dec 27\").",
]

LOOP = """flowchart LR
    G["Google Calendar"]:::ext -- "push notification" --> CON["Google connector"]:::core
    CON -- "origin google" --> BUS["daily-suite bus"]:::svc
    BUS --> CAL["DailyCalendar"]:::core
    CAL -- "calendar.event.updated,<br/>origin google" --> BUS
    BUS --> DOC["DailyDocuments<br/>agenda date"]:::core
    BUS --> NOTE["DailyNotes<br/>prep note"]:::core
    BUS -. "origin is google:<br/>not sent back" .-> CON
    CAL -- "Fred moves it in DailyCalendar,<br/>origin suite" --> BUS
    BUS -- "origin suite: send" --> CON
    CON --> G"""

CONNECTORS = [
    # (system, open for a personal account?, how changes come in, how we change it, permissions asked, phase, cost)
    ("Google Calendar", "Yes", "Push notifications to our HTTPS endpoint, renewed in code before they expire; then a sync token for what changed", "Calendar API", "Calendar events only", "P1", "Free"),
    ("Google Docs and Drive", "Yes", "Drive change notifications for linked files", "Docs and Drive APIs", "Only files the app creates or Fred opens with it (drive.file), not all of Drive", "P1", "Free"),
    ("Google Keep", "No live API for personal accounts", "Not possible", "Not possible", "None", "P1 (import only)", "Free"),
    ("Google Takeout", "Yes", "Fred downloads an export file and uploads it", "Not applicable", "None", "P1", "Free"),
    ("Google Meet", "Partly", "With Google AI Pro ($19.99 a month), Gemini notes and a transcript are saved as a Google Doc in Drive, which the Drive connector can read; without it, no transcripts", "Calendar events can carry a Meet link", "Read the notes Doc: Fred picks it, or read-only Drive for his own use", "P1 (links), P2 (Gemini notes)", "Free; AI Pro is optional"),
    ("Outlook calendar (personal Microsoft account)", "Yes", "Microsoft Graph change notifications, renewed every few days in code", "Graph calendar API", "Calendars.ReadWrite", "P2", "Free"),
    ("OneDrive and Word", "Yes", "Graph change notifications for linked files", "Graph files API; an Office add-in to work inside Word", "Files.ReadWrite (app folder first)", "P2", "Free"),
    ("OneNote", "Yes", "Checked on a schedule (no push for page changes)", "Graph OneNote API", "Notes.ReadWrite", "P3", "Free"),
    ("Teams meetings", "Partly", "Recaps on some personal Microsoft 365 plans (Microsoft's pages disagree; check); otherwise upload the recording", "Graph can create meeting links", "None at first", "P3", "Free"),
    ("Apple iCloud Calendar", "Yes", "CalDAV, checked every few minutes", "CalDAV", "An app-specific password Fred creates", "P2", "Free"),
    ("Zoom (free plan)", "Partly", "Free plan has local recording only: Fred uploads the file", "Zoom API can create meetings", "Meeting read and write", "P2", "Free"),
    ("Any calendar by email", "Yes", "Replies to our invitations (later, SES inbound)", "Standard ICS invitations by email", "None", "P2", "About $0.10 per 1,000 emails (SES)"),
]

CONNECTOR_ARCH = """flowchart LR
    subgraph OUT["Outside systems"]
        GC["Google Calendar"]:::ext
        GD["Google Docs and Drive"]:::ext
        MS["Microsoft Graph<br/>Outlook, OneDrive"]:::ext
        AP["iCloud CalDAV"]:::ext
    end
    GC & GD & MS -- "push notifications" --> HOOK["Webhook endpoint<br/>API Gateway HTTP API"]:::gov
    AP -. "checked every few minutes" .-> POLL["Scheduled checker<br/>Lambda"]:::core
    HOOK --> CON["Connector Lambdas<br/>one per system"]:::core
    POLL --> CON
    CON -- "daily events" --> BUS["daily-suite bus"]:::svc
    BUS -- "changes to send out" --> CON
    CON --> GC & GD & MS & AP
    CON --> TOK[("Tokens<br/>SSM SecureString,<br/>encrypted")]:::data
    CON --> MAP[("Links<br/>our item to theirs,<br/>last sync position")]:::data
    REN["Scheduler<br/>renew subscriptions"]:::svc --> CON"""

PHASE1 = [
    "Inside the suite: the daily-suite bus and the P1 events between DailyNotes, DailyDocuments, DailyCalendar and DailyTasks.",
    "Google Calendar two-way, Google Docs and Drive for linked documents, Google Keep import from Takeout.",
    "Meetings from files: Fred uploads a recording or transcript from Zoom, Meet or Teams, and the minutes and to-dos follow.",
    "No paid plans, no phone numbers, no video rooms. Cost: Lambda, EventBridge (about $1 per million events), API Gateway and DynamoDB at personal volume, which is pennies a month.",
]

NOT_POSSIBLE = [
    "Live sync with Google Keep on a personal account: Google offers its Keep API only to Workspace business accounts.",
    "Automatic Meet transcripts on a free personal account: they need Google AI Pro ($19.99 a month). Teams recaps on personal plans are unclear. Uploading the recording always works.",
    "Changing Google's own screens: we can add our agent inside Docs and Calendar with a Google Workspace add-on (P3), but not change how Google's apps work.",
]

OAUTH = [
    "Fred connects each account once with that company's own sign-in (OAuth). We ask for the narrowest permission that works (see the table).",
    "Tokens are kept encrypted in SSM Parameter Store, readable only by that connector's Lambda; Fred can disconnect any account at any time.",
    "For Fred alone, Google shows an \"unverified app\" notice he clicks through; Google's app verification is needed only before other people use it.",
    "Webhook calls are checked: Google's channel token, Microsoft's client state, and a shared secret in the URL path; anything else is refused.",
]
