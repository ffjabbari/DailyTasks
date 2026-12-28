"""DailyNotes card 009 (morning summary, remember this device, website messages) and its tile. Run after build78.py.
Public-safe: no account IDs, resource names or emails (build_public_suite.py publishes it under /daily/)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import build as B  # noqa: E402
B.DATE = "Dec 28, 2026"

HERO = ("What Fred sees first thing in the morning on his Mac and iPhone: AWS cost, to-dos due and new website messages, "
        "one click from DailyNotes. Visitors to the website see none of it.")
FLOW = """sequenceDiagram
    participant H as Home page
    participant G as Sign-in gate (edge)
    participant A as DailyNotes API
    participant R as Daily Tasks results
    H->>H: hint from DailyNotes in this browser? (no secret)
    alt no hint (every visitor)
        H-->>H: show nothing, send nothing
    else hint present
        H->>G: GET summary with session cookie
        alt session valid or renewed (refresh cookie)
            G->>A: forward
            A->>R: this morning's run (AWS costs)
            A-->>H: AWS total, to-dos due, new messages
            H-->>H: show the Today strip
        else signed out
            G-->>H: redirect to sign-in
            H-->>H: drop the hint, show nothing
        end
    end"""
REMEMBER = """sequenceDiagram
    participant B as Browser
    participant G as Sign-in gate (edge)
    participant C as Cognito
    B->>G: request with expired ID token + refresh cookie
    G->>C: refresh token grant
    C-->>G: new ID token (1 hour)
    G-->>B: 307 to the same URL, new ID cookie
    B->>G: repeat the request
    G-->>B: page or API answer
    Note over B,G: Sign-out revokes the refresh token, which lasts at most 30 days"""
MESSAGES = """flowchart LR
    F[Website contact form] --> L[Contact Lambda]
    L --> E[Email to Fred, unchanged]
    L -. best effort .-> BUS[daily-suite event bus]
    BUS --> IN[DailyNotes inbox]
    IN --> N["Note: Message from name<br/>label messages + reply to-do due today"]
    N --> S[Messages section and Today strip]"""
STRIP = [
    "Under the menu on the home page only, one dark line: <b>AWS $X this month</b>, <b>N to-dos due</b>, <b>N new messages</b>, and <b>Open DailyNotes</b>.",
    "The home page asks for it only when this browser opened DailyNotes in the last 30 days (a same-origin hint; it holds no secret).",
    "The API sits behind the same sign-in gate as DailyNotes. Without a valid session the gate redirects and the strip shows nothing.",
    "Visitors and clients never trigger the call, so nothing odd appears and no sign-in traffic is created for them.",
]
REMEMBER_ITEMS = [
    "Sign-in is Cognito with MFA. ID and access tokens last 1 hour; the refresh token lasts 30 days.",
    "The edge gate keeps the refresh token in an HttpOnly, Secure cookie limited to the private paths. Scripts can't read it.",
    "When the ID token expires the gate renews it and repeats the request (307 keeps the method and body).",
    "Sign-out revokes the refresh token at Cognito and clears the cookies. A lost device stops working within 30 days at most, or at once after a password reset and sign-out.",
    "Result: Fred signs in with MFA about once a month on each device.",
]
MESSAGE_ITEMS = [
    "The contact form still emails Fred first. Sending the suite event is best effort and never blocks or fails the form.",
    "The bus accepts only the contact form's role, one event type (<code>contact.message.received</code>) and one source.",
    "DailyNotes creates one note per message (the event ID is remembered, so retries act once) with a to-do <i>Reply to name</i> due today.",
    "The Messages section shows each message with <b>Reply by email</b> and <b>Mark replied</b> (ticks the to-do).",
    "Turned on and off by the setting <code>/daily/suite/integrations/IU-60/enabled</code>; no code change.",
]
TESTS = [
    ["Gate refresh, renewal, revoke and cookie paths", "27 unit tests on the edge function", "Built and tested"],
    ["Contact form sends the event; email still sent when the bus fails", "10 unit tests", "Built and tested"],
    ["Summary API, contact note created once, message count", "19 unit tests plus live tests", "Built and tested"],
    ["End to end: a form message became one note with a reply to-do", "Live smoke test, Dec 28, 2026", "Built and tested"],
    ["Signed-out visitor sees no strip; API answers signed-out callers with a redirect", "Checked on the live site", "Built and tested"],
    ["Signed in on Mac and iPhone, still signed in after an hour", "Fred checks (MFA)", "To check"],
]
IPHONE = [
    "Open Safari on the iPhone and go to ffjconsultingllc.com/docs2/dailynotes/.",
    "Sign in once with the authenticator code.",
    "Tap Share, then <b>Add to Home Screen</b>, then Add.",
    "The icon opens DailyNotes signed in for 30 days; after that it asks for the code once more.",
]


def h(items):  # items with markup are trusted HTML (written here, not user input)
    return [('!' + i) if '<' in i else i for i in items]


def main():
    s = [
        ("strip", "The Today strip", B.diagram("Who sees what", FLOW) + B.ul(h(STRIP))),
        ("remember", "Remember this device", B.diagram("Renewing a session without asking again", REMEMBER) + B.ul(h(REMEMBER_ITEMS))),
        ("messages", "Website messages", B.diagram("A contact message becomes a note", MESSAGES) + B.ul(h(MESSAGE_ITEMS))),
        ("iphone", "On the iPhone", B.ul(h(IPHONE), ordered=True)),
        ("tests", "Tests", B.table(["What", "How", "Status"], TESTS)),
        ("cost", "Cost", B.ul(["Nothing new runs while idle: one extra Lambda call per page view of the home page by Fred, one event per contact message.",
                                "Expected cost: well under one cent a month."])),
    ]
    docs = B.REPOS / "DailyNotes" / "Docs"
    (docs / "009-morning-summary.html").write_text(
        B.page("009", "Morning summary", "DailyNotes: morning summary, remember this device, messages", "Built and tested", HERO, s))
    idx = docs / "index.html"
    t = idx.read_text()
    if "009-morning-summary.html" not in t:
        tile = """    <div class="card" onclick="window.location.href='009-morning-summary.html'">
      <div class="card-number">009</div>
      <div class="card-icon">☀</div>
      <span class="card-tag">Built and tested</span>
      <h2>009 · Morning summary</h2>
      <p>A Today strip on the home page only Fred sees, 30-day remember-device sign-in, and website messages as notes with a reply to-do.</p>
      <div class="card-footer"><span class="status">Ready</span><a class="card-link" href="009-morning-summary.html">Open →</a></div>
    </div>
"""
        idx.write_text(t.replace("  </div>\n  <footer", tile + "  </div>\n  <footer", 1))
    print("DailyNotes card 009 written")


if __name__ == "__main__":
    main()
