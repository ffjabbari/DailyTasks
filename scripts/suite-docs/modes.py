"""Wrap or Own per use case, version 1 summaries per app, and the configuration section for card 003."""

MEANING = [
    "Wrap: Google or Microsoft does it; the Daily app connects to it (links, index, events, agent on top).",
    "Own: the Daily app does it, because Google or Microsoft can't (or not for a personal account), or we can do it better. The result may still be written into their app.",
    "Both: their feature, with ours on top.",
    "The mode is a setting, not code (card 003): a feature can move from Wrap to Own later when we can do it better.",
]

MODE = {
    # DailyNotes: Keep has no API for personal accounts, so notes live here; OneNote can be wrapped by configuration (P3).
    **{f"UC-N{n:02d}": "Own" for n in range(1, 22)},
    "UC-N01": "Own; Wrap OneNote", "UC-N02": "Own; Wrap OneNote", "UC-N07": "Own; Wrap OneNote", "UC-N10": "Own; Wrap OneNote",
    # DailyCalendar
    "UC-C01": "Wrap", "UC-C02": "Wrap", "UC-C03": "Wrap", "UC-C04": "Own", "UC-C05": "Wrap", "UC-C06": "Wrap", "UC-C07": "Own",
    "UC-C08": "Wrap", "UC-C09": "Own", "UC-C10": "Wrap", "UC-C11": "Wrap", "UC-C12": "Wrap",
    **{f"UC-C{n}": "Own" for n in range(13, 20)},
    "UC-C20": "Wrap", "UC-C21": "Wrap", "UC-C22": "Own", "UC-C23": "Both",
    # DailyDocuments: documents stay in Google Docs (Word in P2); the agent works on them.
    **{f"UC-D{n:02d}": "Wrap" for n in range(1, 11)},
    "UC-D02": "Both", "UC-D11": "Own", "UC-D12": "Own", "UC-D13": "Own", "UC-D14": "Own", "UC-D15": "Own", "UC-D16": "Own",
    "UC-D17": "Wrap", "UC-D18": "Wrap", "UC-D19": "Own", "UC-D20": "Own", "UC-D21": "Wrap",
    # DailyMeetings: calls stay in Meet, Teams or Zoom; what happens around them is ours.
    **{f"UC-M{n:02d}": "Wrap" for n in range(1, 10)},
    "UC-M10": "Both", **{f"UC-M{n}": "Own" for n in range(11, 18)}, "UC-M18": "Wrap", "UC-M19": "Own", "UC-M20": "Own", "UC-M21": "Own",
}

V1 = {
    "DailyNotes": [
        "Own: the notes, checklists, labels, reminders and to-dos live in DailyNotes, because Google Keep has no API for personal accounts.",
        "Import: Google Keep from a Takeout export, once (IU-50).",
        "Wrap later by configuration: OneNote pages (P3), for anyone who keeps notes there.",
        "Own on top: capture by voice, auto-labels and links, ask your notes with citations, to-dos from meetings and documents, the morning digest.",
    ],
    "DailyDocuments": [
        "Wrap: documents stay in Google Docs (Word in P2). Version 1 has no editor of its own; Fred edits in Google Docs as today.",
        "DailyDocuments holds links, an index for search and questions, templates, citations and the events (IU-10 to IU-17).",
        "Own on top: drafts from your own notes and meetings, edits by instruction, fact checks, agendas and minutes, the review tile.",
        "Agent edits in Wrap mode: Google's Docs API can't create tracked suggestions, so the agent adds its change as a comment with the proposed text, or writes into a copy for Fred to compare.",
        "Own later by configuration: an editor of our own (Tiptap and Yjs) with real tracked suggestions, only if it proves better.",
    ],
    "DailyCalendar": [
        "Wrap: events live in Google Calendar (Outlook and iCloud in P2). DailyCalendar keeps a synced copy and an index over all of them, two-way (Fred's decision: both).",
        "Own on top: one view across vendors, scheduling by conversation, find a time across vendors, briefings, the morning plan, agendas and prep notes per meeting.",
        "Own later by configuration: events stored only in DailyCalendar, for anything Fred doesn't want in Google.",
    ],
    "DailyMeetings": [
        "Wrap: calls happen in Google Meet, Teams or Zoom, as today; event links point to them.",
        "Own on top: transcripts of uploaded recordings (Transcribe), minutes, decisions, action items with owners, follow-ups, ask across meetings.",
        "Both: Gemini's Meet notes (with Google AI Pro) read from Drive when present; our own transcript otherwise.",
        "Own later by configuration: our own rooms on the Chime SDK, only if they add something Meet and Teams don't.",
    ],
}

WRAP_RULE = "Wrap first: use what Google and Microsoft already do, and replace a function only where we can do it better. Each feature's mode (Wrap, Own, Both or off) is a setting."

CONFIG_INTRO = [
    "Every Daily app reads its behavior from settings and data, not from code: which features are on, whether each is Wrap or Own, which provider it uses, which integration events are on, which models the agent uses.",
    "Settings live in AWS SSM Parameter Store (standard parameters, free), one tree per app plus one for the suite.",
    "A change is checked against a schema before it is saved, recorded with who and when, and can be undone (the LendingEngine pattern: validated settings with history and undo).",
    "Apps read settings at the start of each request, cached for a minute, so a change takes effect without a deploy.",
    "Data-driven parts: the integration catalog (card 004) generates the event bus rules; templates, label rules and automation rules are records, not code.",
]

CONFIG_TREE = """/daily/suite/integrations/IU-20/enabled            true
/daily/suite/integrations/IU-30/enabled            true
/daily/suite/confirm-before-sending                true
/daily/dailycalendar/providers                     google            (later: google,microsoft,apple)
/daily/dailycalendar/features/events/mode          wrap              (wrap, own, off)
/daily/dailycalendar/features/briefing/mode        own
/daily/dailycalendar/features/briefing/minutes     10
/daily/dailydocuments/providers                    google
/daily/dailydocuments/features/editor/mode         wrap              (own: our editor, later)
/daily/dailydocuments/features/agent-edits/as      comment           (comment, copy, suggestion when own)
/daily/dailynotes/features/notes/mode              own               (wrap: OneNote, later)
/daily/dailymeetings/features/calls/mode           wrap              (own: Chime SDK rooms, later)
/daily/dailymeetings/features/transcripts/source   upload            (upload, gemini-notes, own-rooms)
/daily/<app>/agent/models/<step>                   a Bedrock model on the approved list
/daily/<app>/voice/enabled                         true"""

CONFIG_FLOW = """flowchart LR
    F(("Fred<br/>a settings page,<br/>or by voice")):::user --> CHK{"Schema check<br/>allowed values,<br/>dependencies"}:::gov
    CHK -- "ok" --> SSM[("SSM Parameter Store<br/>/daily/...")]:::data
    CHK -- "refused" --> WHY["Explains why"]:::svc
    SSM --> HIST[("History<br/>who, when, old value")]:::data
    HIST -. "undo" .-> SSM
    SSM --> APPS["Daily apps<br/>read at each request,<br/>cached a minute"]:::core
    CAT[("Integration catalog<br/>card 004")]:::data --> RULES["Event bus rules<br/>generated, on or off<br/>per IU setting"]:::svc
    SSM --> RULES"""
