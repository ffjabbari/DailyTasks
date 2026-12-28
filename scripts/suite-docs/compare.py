"""Card 006: how the Daily suite compares with Google and Microsoft for one person on personal accounts."""

HERO = ("What Google and Microsoft give one person today, on personal accounts, free and paid, next to what the Daily suite would give. "
        "Not a company comparison: no admins, no business plans, just Fred and his own accounts.")

SCOPE = [
    "One person, personal accounts: a Gmail account and a personal Microsoft account. No Google Workspace or Microsoft 365 business plans.",
    "Prices and features are from Google's and Microsoft's own pages and support articles, read Dec 27, 2026. They change often; check before relying on one.",
    "\"Daily\" means the planned Daily suite (designed, not built). Its numbers are estimates until it runs.",
]

PLANS = [
    ("Google, free", "$0", "Calendar, Keep, Docs, Drive (15 GB shared), Meet (group calls up to 60 minutes), the Gemini app with connected Google apps"),
    ("Google AI Plus", "$4.99 a month", "More Gemini use and a daily brief in the Gemini app"),
    ("Google AI Pro", "$19.99 a month", "Gemini inside Gmail and Docs, Gemini \"Take notes for me\" in Meet (notes and transcript saved as a Google Doc), 5 TB storage"),
    ("Microsoft, free", "$0", "Outlook.com mail and calendar, OneNote, Word on the web, OneDrive (5 GB), Teams free, the Copilot app"),
    ("Microsoft 365 Personal", "$99.99 a year", "Desktop Word and OneNote, Copilot inside the apps with a monthly AI allowance, 1 TB OneDrive"),
    ("Microsoft 365 Premium", "$19.99 a month", "Higher Copilot use and newer AI features"),
    ("Daily suite (planned)", "About $1 to $5 a month on AWS", "Pay per use: Bedrock tokens, voice by the second, pennies of Lambda and storage; plus Fred's time to build and run it"),
]

# Integration and agent comparison for an individual. Columns: Google (personal), Microsoft (personal), Daily suite.
INTEGRATION = [
    ("One agent across all your apps", "Gemini reaches Google's own apps well; outside Google, little", "Copilot reaches Microsoft's own apps; some connectors to others", "One agent over the Daily apps and, through connectors, Google, Microsoft, iCloud and Zoom together"),
    ("Works across vendors", "Google apps mostly; Calendar can subscribe to other calendars (read only)", "Microsoft apps mostly; Outlook can add some other calendars", "Designed for both: Google Calendar and Outlook two-way, iCloud by CalDAV, Docs and Word, Zoom files"),
    ("One action creates things in other apps", "Some built in: Meet notes become a Doc; Calendar shows Meet links", "Some built in: Teams recaps, Outlook to-dos", "Every feature: 38 integration use cases as events (card 004), e.g. a meeting creates an agenda, a prep note and follow-up holds"),
    ("Your own automation rules", "Apps Script, if you write code", "Power Automate (limited on personal accounts)", "Rules on the event bus; the agent can set them up from a sentence"),
    ("Morning view of everything", "Gemini daily brief (paid plan), Google apps only", "Copilot app briefings, Microsoft apps only", "Daily Tasks tab and iMessage: calendar, to-dos, documents, meetings, AWS costs, stocks, anything DailyTaskable"),
    ("Voice", "Strong: Gemini Live, voice typing in Docs", "Strong: Copilot voice, dictation in Word", "Voice in every action through the same agent; no audio kept by default"),
    ("Meeting notes", "With AI Pro: Gemini notes for Meet calls", "Partly: Teams recaps on some personal plans; check before relying on it", "From uploaded recordings of any call (Zoom, Meet, Teams), into minutes and to-dos"),
    ("Who holds your data", "Google", "Microsoft", "Fred's own AWS account, with copies and links to Google and Microsoft items"),
    ("Which AI models", "Google's", "Microsoft's (OpenAI-based)", "Choice of models on Amazon Bedrock, per task"),
    ("Can be extended", "Add-ons and APIs, inside Google's rules", "Add-ins and Graph, inside Microsoft's rules", "Fully: it is Fred's code; new Daily apps join by events"),
]

BETTER_THERE = [
    "Polish and reliability: years of work, native phone apps, offline modes, real-time co-editing that just works.",
    "Video meetings: Meet and Teams are mature; building our own rooms is the hardest part of the suite (planned last).",
    "Sharing with other people: everyone already has Google or Microsoft; our apps start single user.",
    "Security and support at scale, and no maintenance for Fred.",
    "Price at the start: their free tiers cost nothing and need no building.",
]

DIFFERENT_HERE = [
    "Not tied to one vendor: one agent and one morning view over Google and Microsoft at the same time.",
    "Event-driven by design: every feature can create or update something in another app (card 004), not just the links each vendor chooses.",
    "Personal glue that neither vendor will build: Fred's AWS costs, BuyStock signals and any future DailyTaskable app on the same morning tiles.",
    "Fred owns it: the data, the rules, the models, and how it grows.",
    "A portfolio piece: an agentic, event-driven suite on AWS that shows how such systems are built, which matters for FFJ Consulting.",
]

DESIGN = [
    "Extend, don't replace: keep using Google Calendar, Docs, Meet and Outlook; the Daily apps add the agent, the events and the cross-vendor view.",
    "Don't rebuild what they do well: no video rooms early; ingest Meet's Gemini notes and Teams or Zoom recordings instead.",
    "If Fred subscribes to Google AI Pro later, DailyMeetings reads the Gemini notes Doc from Drive (Fred picks it, or a read-only Drive permission for his own use).",
    "Compete on the glue: the integration use cases, the morning view and one agent across vendors are the core; editors and calendars stay simple at first.",
    "Phase 1 stays near zero cost: free APIs, personal accounts, pay-per-use AWS.",
]

# Per app: the counterpart features, Google personal vs Microsoft personal vs the Daily app.
PER_APP = {
    "DailyNotes": [
        ("Notes, checklists, labels", "Keep: yes, free", "OneNote: notebooks and pages, free; Sticky Notes", "Yes, plus auto-labels and links"),
        ("Voice notes", "Keep: record with transcript", "OneNote: dictation; audio recording in the desktop app", "Speak a note; the agent files it as note, to-do or reminder"),
        ("Reminders", "Keep: time and place", "Outlook and To Do reminders", "Time (P1), place and event (later)"),
        ("Ask your notes", "Gemini app can search Keep", "Copilot in OneNote (paid plan)", "Answers with citations across all notes"),
        ("To-dos from meetings and documents", "Separate (Google Tasks)", "Separate (Microsoft To Do)", "Arrive as checklists with owners and due dates (IU-10, IU-30, IU-31)"),
        ("Open to other apps", "No Keep API for personal accounts", "OneNote Graph API", "Events to every Daily app; Keep import by Takeout"),
    ],
    "DailyDocuments": [
        ("Rich documents", "Docs: yes, free", "Word on the web free; desktop with Personal", "Yes, simpler at first"),
        ("Real-time co-editing", "Yes", "Yes", "Later (single user first)"),
        ("AI writing help", "Gemini in Docs (AI Pro)", "Copilot in Word (Personal)", "Drafts from your own notes and meetings, with a citation for each borrowed fact"),
        ("Agent edits", "Suggesting mode; Gemini rewrites in place", "Track changes; Copilot rewrites in place", "Every agent change is proposed (a comment or a copy in Google Docs), with a never-change check on names, numbers and dates"),
        ("Agendas and minutes", "Templates; Meet notes Doc (AI Pro)", "Templates; Teams recap", "Created by events from calendar and meetings (IU-11, IU-12, IU-20)"),
        ("Open to other apps", "Docs and Drive APIs", "Graph files API, Word add-ins", "Linked both ways to Google Docs and Word"),
    ],
    "DailyCalendar": [
        ("Calendars and events", "Google Calendar: full, free", "Outlook calendar: full, free", "Own store plus two-way Google sync (Fred's decision), Outlook and iCloud in P2"),
        ("Booking pages", "Yes (appointment schedules)", "Bookings (business plans)", "Later"),
        ("Scheduling by conversation", "Gemini can add and find events", "Copilot can help in Outlook (paid plan)", "Books, moves and negotiates times, then drafts the invite for OK"),
        ("Several vendors in one view", "Subscribe to others, read only", "Add some others", "Google, Outlook and iCloud together, two-way"),
        ("Meeting prep", "Event details and Meet link", "Event details and Teams link", "Agenda and prep note created for each meeting (IU-20, IU-21), briefing 10 minutes before (IU-25)"),
        ("Morning plan", "Daily brief in the Gemini app (paid)", "Copilot briefing", "Daily Tasks tile with conflicts and free blocks"),
    ],
    "DailyMeetings": [
        ("Video calls", "Meet: free, up to 60 minutes for groups", "Teams free: group calls with limits", "Later (Chime SDK rooms); use Meet, Teams and Zoom first"),
        ("Notes and transcripts", "Gemini notes with AI Pro", "Recap on some personal plans; check", "From any call's recording or transcript (IU-30)"),
        ("Action items", "Next steps in the Gemini notes Doc", "Follow-up tasks in a recap", "To-dos in DailyNotes with owners, minutes in DailyDocuments, follow-up holds in DailyCalendar"),
        ("Ask across meetings", "Per meeting", "Per meeting", "Across all meetings, with citations"),
        ("Works with other vendors' calls", "Gemini notes also work in Zoom and Teams calls (with AI Pro)", "Teams calls", "Any recording Fred uploads"),
    ],
}

SOURCES = [
    ("Google AI plans", "https://one.google.com/intl/en_us/about/google-ai-plans/"),
    ("Gemini subscriptions", "https://gemini.google/us/subscriptions/?hl=en"),
    ("\"Take notes for me\" in Google Meet", "https://support.google.com/meet/answer/14754931"),
    ("Gemini notes for Google AI Pro subscribers", "https://blog.google/products-and-platforms/products/workspace/take-notes-for-me/"),
    ("Microsoft 365 plans compared", "https://www.microsoft.com/en-us/microsoft-365/buy/compare-all-microsoft-365-products"),
    ("Recap in Microsoft Teams for personal use", "https://support.microsoft.com/en-us/teams/meetings/recap-microsoft-teams-personal-use"),
]
