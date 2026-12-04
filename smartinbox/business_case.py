"""The business case behind SmartInbox: landscape, stakeholders, AS-IS diagnosis, alternatives,
TO-BE blueprint, technology choices, value and roadmap.

All text for the Transformation page lives here, so it can be edited without touching the page code.
Rules for this file:
- Scores and influence ratings are the project team's JUDGEMENT, and are labelled as such.
- Stakeholder pain points are HYPOTHESES until interviews confirm them (docs/stakeholder_engagement.md).
- Measured results are never typed in here; the page links to the KPIs page, which computes them.
"""

# ---------------------------------------------------------------------------------------------
# 1. Business landscape
# ---------------------------------------------------------------------------------------------
CONTEXT = (
    "**Meridian Advisory** (a fictional, representative firm) is a mid-sized professional services company. "
    "Client services managers such as **Alex Morgan** sit between clients, internal experts, finance and "
    "leadership, and almost all of that coordination runs through **email**. The same inbox carries client "
    "requests, invoices, meeting changes, complaints, internal approvals and a large amount of noise."
)

PROCESSES = [
    {"tag": "Core process", "title": "Client service requests",
     "text": "Clients ask for reports, changes and answers. Speed and accuracy drive satisfaction and renewals."},
    {"tag": "Cash flow", "title": "Billing and collections",
     "text": "Invoices, payment reminders and disputes arrive by email. Slow answers delay payment."},
    {"tag": "Coordination", "title": "Meetings and scheduling",
     "text": "Invitations, reschedules and agenda changes need a quick, correct response."},
    {"tag": "Risk", "title": "Escalations and complaints",
     "text": "Support issues and unhappy clients need same-day attention from the right person."},
    {"tag": "Internal", "title": "Approvals and updates",
     "text": "Colleagues and leadership send approvals, FYIs and requests that compete for attention."},
    {"tag": "Noise", "title": "Newsletters and promotions",
     "text": "Marketing and automated notifications fill the same list and hide what matters."},
]

DEPENDENCIES = [
    ("Mailbox and calendar", "Google Workspace (Gmail and Google Calendar). Microsoft 365 would need a different connector."),
    ("People", "The inbox owner decides and replies; the team lead sets service targets; IT approves access."),
    ("Other systems", "CRM and finance systems hold client and invoice data. Out of scope for this version."),
    ("Rules and policy", "Data protection and IT security policies limit what may read or store email."),
]

CHALLENGES = [
    {"title": "Volume and mixed importance", "text": "Urgent client emails sit in the same list as newsletters."},
    {"title": "No shared idea of 'urgent'", "text": "Each person prioritises differently, and differently each day."},
    {"title": "Commitments live in memory", "text": "Nobody can see what needs a reply and by when."},
    {"title": "Little visibility for managers", "text": "Delays are found when the client complains."},
]

# ---------------------------------------------------------------------------------------------
# 2. Stakeholders (pain points are hypotheses until validated in interviews)
# ---------------------------------------------------------------------------------------------
STAKEHOLDERS = [
    {"Stakeholder": "Client services manager (inbox owner)", "Role": "Primary user",
     "Pain points (hypothesis)": "Important requests buried; scanning the inbox many times a day; forgotten follow-ups",
     "Needs and expectations": "See what matters first, with deadlines; stay in control of every reply",
     "Influence": 4, "Interest": 5, "How engaged": "Co-design and pilot user"},
    {"Stakeholder": "Team lead / head of client services", "Role": "Sponsor",
     "Pain points (hypothesis)": "No view of pending or overdue responses; hears about delays from clients",
     "Needs and expectations": "Response-time visibility; fair workload; evidence before rollout",
     "Influence": 5, "Interest": 5, "How engaged": "Sets targets and the automation level"},
    {"Stakeholder": "Clients (senders)", "Role": "Receive the service",
     "Pain points (hypothesis)": "Slow or missed replies; having to chase",
     "Needs and expectations": "Timely, correct answers",
     "Influence": 5, "Interest": 4, "How engaged": "Indirect: response-time KPI and feedback"},
    {"Stakeholder": "Finance team", "Role": "Owns billing",
     "Pain points (hypothesis)": "Invoice queries and disputes wait in personal inboxes",
     "Needs and expectations": "Finance emails flagged and answered on time",
     "Influence": 3, "Interest": 3, "How engaged": "Consulted on Finance rules"},
    {"Stakeholder": "IT and security", "Role": "Approves access",
     "Pain points (hypothesis)": "Unapproved tools; email data leaving the firm",
     "Needs and expectations": "Least privilege, no automatic sending, audit trail, no secrets in code",
     "Influence": 5, "Interest": 3, "How engaged": "Approves accounts and permissions"},
    {"Stakeholder": "Compliance / data protection", "Role": "Guards personal data",
     "Pain points (hypothesis)": "AI tools processing personal data without a lawful basis",
     "Needs and expectations": "Synthetic data first; consent for any real pilot; AI only on request",
     "Influence": 4, "Interest": 2, "How engaged": "Reviews before any real-email pilot"},
]

STAKEHOLDER_NOTE = (
    "These pain points are **working hypotheses** from the brief and desk research, not interview findings. "
    "They are validated with short interviews (question guide and a place to record answers in "
    "`docs/stakeholder_engagement.md`). Influence and interest are the team's judgement on a 1 to 5 scale."
)

# ---------------------------------------------------------------------------------------------
# 3. AS-IS diagnosis
# ---------------------------------------------------------------------------------------------
AS_IS_LANES = ["Sender (client, colleague, vendor)", "Inbox owner (client services manager)", "Team lead"]
AS_IS_STEPS = [
    {"id": "a1", "lane": 0, "row": 0, "kind": "start", "title": "Email sent",
     "detail": "Request, invoice, complaint, invite or newsletter"},
    {"id": "a2", "lane": 1, "row": 1, "kind": "manual", "pain": "P1", "title": "Lands in one long list",
     "detail": "Sorted by time, not by importance"},
    {"id": "a3", "lane": 1, "row": 2, "kind": "manual", "pain": "P2", "title": "Scan subjects again and again",
     "detail": "Several passes a day; constant context switching"},
    {"id": "a4", "lane": 1, "row": 3, "kind": "manual", "pain": "P3", "title": "Decide urgency in your head",
     "detail": "No shared rule; differs by person and by day"},
    {"id": "a5", "lane": 1, "row": 4, "kind": "manual", "pain": "P4", "title": "Star it or leave it unread",
     "detail": "The reply-by deadline lives in memory"},
    {"id": "a6", "lane": 1, "row": 5, "kind": "manual", "pain": "P5", "title": "Reply when remembered",
     "detail": "Often late; every reply written from scratch"},
    {"id": "a7", "lane": 0, "row": 6, "kind": "start", "title": "Waits, chases, escalates",
     "detail": "Chasers add even more email"},
    {"id": "a8", "lane": 2, "row": 6, "kind": "manual", "pain": "P6", "title": "Hears about delays late",
     "detail": "No view of what is pending or overdue"},
]
AS_IS_EDGES = [("a1", "a2"), ("a2", "a3"), ("a3", "a4"), ("a4", "a5"), ("a5", "a6"), ("a6", "a7"),
               ("a7", "a8", "escalation")]

PAIN_POINTS = [
    {"#": "P1", "Pain point": "Important emails buried", "Effect on the business": "Slow answers to clients; missed escalations",
     "Root cause": "The inbox sorts by time", "TO-BE response": "Priority score, labels and a High-priority view",
     "KPI that tracks it": "High-priority recall (target 95% or more)"},
    {"#": "P2", "Pain point": "Repeated scanning", "Effect on the business": "Hours lost to sorting; context switching",
     "Root cause": "No triage step", "TO-BE response": "Automatic triage; only unsure emails go to a person",
     "KPI that tracks it": "Automation rate (target 70% or more); triage time saved (estimate)"},
    {"#": "P3", "Pain point": "Inconsistent urgency", "Effect on the business": "Unpredictable service quality",
     "Root cause": "Judgement stays in people's heads", "TO-BE response": "One transparent points system, with reasons",
     "KPI that tracks it": "Priority accuracy (target 85% or more)"},
    {"#": "P4", "Pain point": "Deadlines in memory", "Effect on the business": "Forgotten commitments",
     "Root cause": "No system of record for replies", "TO-BE response": "Reply-by deadline, Timeline and calendar reminder",
     "KPI that tracks it": "Pending-response visibility (target 100%)"},
    {"#": "P5", "Pain point": "Late replies written from scratch", "Effect on the business": "Chasers, rework, unhappy clients",
     "Root cause": "No reminders and no drafts", "TO-BE response": "Timeline plus reply drafts; a person edits and sends",
     "KPI that tracks it": "Overdue count; response time (pilot)"},
    {"#": "P6", "Pain point": "No manager visibility", "Effect on the business": "Problems found only after complaints",
     "Root cause": "No shared data", "TO-BE response": "KPI page with overdue, pending and review figures",
     "KPI that tracks it": "KPIs reviewed weekly by the team lead"},
]

WASTE = [  # lean view of the AS-IS process
    {"tag": "Waiting", "title": "Replies wait in memory", "text": "Work sits idle until someone remembers it.", "kind": "pain"},
    {"tag": "Over-processing", "title": "The same email read many times", "text": "Each scan repeats the same judgement.", "kind": "pain"},
    {"tag": "Defects and rework", "title": "Missed requests cause chasers", "text": "Every miss creates more email and more work.", "kind": "pain"},
    {"tag": "Motion", "title": "Switching between tools", "text": "Inbox, calendar and notes are checked separately.", "kind": "pain"},
]

# ---------------------------------------------------------------------------------------------
# 4. Alternatives, beyond automation
# ---------------------------------------------------------------------------------------------
CRITERIA = {  # weight of each criterion (sums to 1); the team's judgement
    "Impact": 0.30, "Privacy": 0.20, "Cost": 0.15, "Explainable": 0.15, "Adoption": 0.10, "Scale": 0.10,
}
CRITERIA_MEANING = ("Impact = fixes pain points P1 to P6; Privacy = privacy and risk; Cost = money and effort; "
                    "Explainable = can be explained and measured; Adoption = ease of adoption; Scale = scalability.")
ALTERNATIVES = [
    {"Option": "A1. Keep manual triage and Gmail filters", "Type": "No change",
     "Scores": [1, 5, 5, 3, 5, 2], "Main trade-off": "Free and familiar, but nothing changes"},
    {"Option": "A2. Team email charter only", "Type": "Process redesign",
     "Scores": [2, 5, 5, 3, 3, 3], "Main trade-off": "Subject tags and reply norms help, but clients will not follow them"},
    {"Option": "A3. Shared mailbox with a triage rota", "Type": "Process redesign",
     "Scores": [3, 3, 2, 4, 3, 1], "Main trade-off": "Clear ownership, but costs a person's time every day"},
    {"Option": "A4. Helpdesk ticketing tool", "Type": "Buy software",
     "Scores": [3, 4, 2, 4, 2, 4], "Main trade-off": "Strong for support emails, too heavy for a mixed inbox"},
    {"Option": "A5. Commercial AI email assistant", "Type": "Buy software",
     "Scores": [4, 2, 2, 2, 4, 5], "Main trade-off": "Polished, but paid per user, opaque and data goes to a vendor"},
    {"Option": "A6. Large language model decides everything", "Type": "Build with Gen-AI",
     "Scores": [4, 2, 3, 2, 3, 4], "Main trade-off": "Flexible, but answers vary, cost per email, hard to audit"},
    {"Option": "A7. Process redesign plus hybrid SmartInbox", "Type": "Redesign + build (chosen)",
     "Scores": [4, 4, 5, 5, 4, 3], "Main trade-off": "Explainable and free; accuracy on real email still to prove"},
]
WHAT_WOULD_CHANGE = [
    "If the pilot shows accuracy on real email below the targets, add a language model only for the emails the "
    "classic model is unsure about (A6 as a fallback), and measure again.",
    "If support emails dominate the volume, move them to a ticketing tool (A4) and keep SmartInbox for the rest.",
    "If clients and colleagues adopt subject tags, the charter (A2) does more of the work and the model less.",
]

TASK_SPLIT = [
    {"Task": "Read and sort every email", "AS-IS": "Person", "TO-BE": "SmartInbox",
     "Why": "Repetitive and rule-like; can be measured"},
    {"Task": "Category and priority when the model is confident", "AS-IS": "Person", "TO-BE": "SmartInbox, with reasons",
     "Why": "Consistent, explainable, checked on test emails"},
    {"Task": "Category and priority when the model is unsure", "AS-IS": "Person", "TO-BE": "Person (Review Queue)",
     "Why": "Needs judgement and accountability"},
    {"Task": "Remember reply-by deadlines", "AS-IS": "Memory", "TO-BE": "SmartInbox Timeline and Calendar",
     "Why": "Systems remember better than people"},
    {"Task": "Write the reply", "AS-IS": "Person, from scratch", "TO-BE": "Draft by template or AI; person edits",
     "Why": "Faster writing; the person owns tone and facts"},
    {"Task": "Send the reply", "AS-IS": "Person", "TO-BE": "Person, always",
     "Why": "Never automated: trust, accountability, client relationship"},
    {"Task": "Set targets and the automation level", "AS-IS": "Nobody", "TO-BE": "Team lead",
     "Why": "A business decision, not a technical one"},
    {"Task": "Agree team email norms (subject tags, reply times)", "AS-IS": "Nobody", "TO-BE": "The team",
     "Why": "Some fixes are not technology"},
]

# ---------------------------------------------------------------------------------------------
# 5. TO-BE blueprint
# ---------------------------------------------------------------------------------------------
TO_BE_LANES = ["Sender", "SmartInbox (automated)", "Inbox owner (human in the loop)", "Team lead"]
TO_BE_STEPS = [
    {"id": "t1", "lane": 0, "row": 0, "kind": "start", "title": "Email sent", "detail": "The same emails as today"},
    {"id": "t2", "lane": 1, "row": 1, "kind": "auto", "fix": "P1 P3", "title": "Read and analyse",
     "detail": "Category, priority, action and reply-by deadline, with reasons"},
    {"id": "t3", "lane": 1, "row": 2, "kind": "auto", "fix": "P2", "title": "Confidence check",
     "detail": "Rules and model agree, and confidence is high enough?"},
    {"id": "t9", "lane": 3, "row": 2, "kind": "human", "title": "Sets the automation level",
     "detail": "How sure SmartInbox must be to act alone"},
    {"id": "t4", "lane": 1, "row": 3, "kind": "auto", "fix": "P4", "title": "Label and schedule",
     "detail": "Gmail labels, Timeline and calendar reminder"},
    {"id": "t5", "lane": 2, "row": 3, "kind": "human", "title": "Review Queue",
     "detail": "Confirm or correct; each decision is logged and teaches the model"},
    {"id": "t6", "lane": 1, "row": 4, "kind": "auto", "fix": "P5", "title": "Draft a reply",
     "detail": "Template, or AI on click; never sent automatically"},
    {"id": "t7", "lane": 2, "row": 5, "kind": "human", "title": "Edit and send",
     "detail": "From the person's own email program"},
    {"id": "t10", "lane": 3, "row": 5, "kind": "human", "fix": "P6", "title": "Reviews KPIs weekly",
     "detail": "Overdue, pending, automation and review rates"},
    {"id": "t8", "lane": 0, "row": 6, "kind": "start", "title": "Gets a timely answer",
     "detail": "Fewer chasers, better experience"},
]
TO_BE_EDGES = [("t1", "t2"), ("t2", "t3"), ("t9", "t3", "sets the bar"), ("t3", "t4", "confident"),
               ("t3", "t5", "not sure"), ("t5", "t4"), ("t4", "t6"), ("t6", "t7"), ("t7", "t8")]

FRAMEWORK = [
    ("Sources", "Synthetic inbox of 600 emails for the demo; a separate Gmail test account (read-only fetch) on the laptop."),
    ("Intelligence", "Transparent rules plus a TF-IDF and logistic regression model for category and action; "
                     "a points system for priority; date patterns for reply-by deadlines; a confidence score and "
                     "reasons for every decision."),
    ("Human control", "Review Queue for unsure emails; preview and typed confirmation before any write; "
                      "account guard that only accepts the test account."),
    ("Workflow", "Inbox views and filters, Timeline of deadlines, reply drafts (template, or AI on click), "
                 "learning from reviews (retrain, compare, a person adopts)."),
    ("Integrations", "Gmail labels under SmartInbox/, Google Calendar events marked [SmartInbox], "
                     "OpenRouter for optional AI drafts."),
    ("Data and governance", "SQLite file on the laptop, a log of every human decision, no secrets in code, "
                            "synthetic data first, nothing ever sent, deleted or archived."),
    ("Insight", "KPIs page: proposed targets next to measured results, automation trade-off, time-saved estimate."),
]
SCOPE_IN = ["Gmail: read emails and add or remove SmartInbox labels (test account)",
            "Google Calendar: create [SmartInbox] reminders with no attendees",
            "OpenRouter: one email sent only when the person clicks Draft with AI"]
SCOPE_OUT = ["Sending, deleting or archiving email (never)",
             "Outlook / Microsoft 365 (later, through Microsoft Graph)",
             "CRM and finance systems (later, for client context)",
             "A shared team queue and single sign-on (pilot phase)"]

# ---------------------------------------------------------------------------------------------
# 6. Technology choices and selection strategy
# ---------------------------------------------------------------------------------------------
TECH_MATRIX = [
    {"Layer": "User interface", "Options considered": "Streamlit; React web app; Power Apps (low-code)",
     "Chosen": "Streamlit", "Complexity": "Low", "Cost": "Free", "Scalability": "Medium", "Flexibility": "Medium",
     "Why": "Pure Python, quick to change, free hosting for the demo; React only if it becomes a product"},
    {"Layer": "Decision engine", "Options considered": "Rules plus classic ML; language model only; SaaS assistant",
     "Chosen": "Rules + TF-IDF logistic regression", "Complexity": "Low", "Cost": "Free", "Scalability": "High",
     "Flexibility": "Medium",
     "Why": "Explainable, measurable on held-out emails, same answer every run, runs offline in milliseconds"},
    {"Layer": "Gen-AI", "Options considered": "None; language model for everything; language model for drafts only",
     "Chosen": "Drafts only, on click", "Complexity": "Low", "Cost": "Free model", "Scalability": "Medium",
     "Flexibility": "High", "Why": "Writing is where Gen-AI helps most; decisions stay explainable; a person sends"},
    {"Layer": "Storage", "Options considered": "SQLite; PostgreSQL; Google Sheets",
     "Chosen": "SQLite", "Complexity": "Low", "Cost": "Free", "Scalability": "Low", "Flexibility": "Medium",
     "Why": "No server or password for a prototype; move to PostgreSQL for a shared team queue"},
    {"Layer": "Email and calendar", "Options considered": "Gmail and Calendar APIs; Apps Script; Zapier or Make",
     "Chosen": "Official Google APIs", "Complexity": "Medium", "Cost": "Free within quota", "Scalability": "High",
     "Flexibility": "High", "Why": "Least-privilege permissions, testable with fakes, no per-task fees"},
    {"Layer": "Hosting", "Options considered": "Laptop plus Streamlit Community Cloud; cloud server; company server",
     "Chosen": "Laptop for real email; Community Cloud for the synthetic demo", "Complexity": "Low", "Cost": "Free",
     "Scalability": "Low", "Flexibility": "Medium", "Why": "Real email never leaves the laptop; the public demo holds only synthetic data"},
    {"Layer": "Quality", "Options considered": "Manual checks; automated tests with fake services",
     "Chosen": "pytest with fake Google and AI services", "Complexity": "Medium", "Cost": "Free", "Scalability": "High",
     "Flexibility": "High", "Why": "Every feature is checked in about two minutes, without a real account"},
]
PRINCIPLES = [
    {"tag": "1", "title": "Business need first", "text": "Each component must fix a named pain point (P1 to P6), not just look clever."},
    {"tag": "2", "title": "Simplest thing that can be measured", "text": "Explainable rules and classic ML first; add complexity only where it earns its place."},
    {"tag": "3", "title": "Privacy by design", "text": "Synthetic data first, a separate test account, least privilege, nothing sent automatically."},
    {"tag": "4", "title": "Free and swappable", "text": "Open source and standard formats: SQLite to PostgreSQL, Gmail to Microsoft Graph, any AI model."},
    {"tag": "5", "title": "Gen-AI where it is low risk", "text": "Drafting text with a person in charge, not making decisions."},
]
SCALE_PATH = [
    ("Prototype (now)", "One laptop, synthetic data and a test account; free."),
    ("Pilot (5 to 20 users)", "Same code; PostgreSQL for a shared review queue; sign-in; weekly KPI review."),
    ("Firm-wide", "Hosted service; Gmail push notifications or Microsoft Graph; single sign-on; central retraining "
                  "and monitoring."),
]
GENAI_PRODUCT = (
    "**In the product, AI drafts and people decide.** Classification uses classic machine learning with reasons "
    "that a person can check. Gen-AI only writes a reply draft when the person clicks, the email is treated as "
    "data (not instructions), and nothing is ever sent automatically."
)
GENAI_PROCESS = (
    "**In building it, AI was an assistant, not the architect.** An AI coding assistant wrote most of the code to "
    "the student's specification. The student framed the problem, set the constraints (synthetic data first, a "
    "separate test account, never send email), chose between the options on these tabs and accepted results only "
    "when a test or a measurement backed them. The decision record is in `docs/decision_record.md`."
)

# ---------------------------------------------------------------------------------------------
# 7. Value and roadmap
# ---------------------------------------------------------------------------------------------
BENEFITS = [
    {"tag": "Clients", "title": "Faster, more reliable replies", "text": "Measured by the overdue count now and response time in a pilot."},
    {"tag": "Risk", "title": "Nothing urgent missed", "text": "High-priority recall, target 95% or more."},
    {"tag": "Productivity", "title": "Less time sorting", "text": "Automation rate, target 70% or more; time saved is an estimate until a pilot times it."},
    {"tag": "Consistency", "title": "One way to prioritise", "text": "Priority accuracy, target 85% or more."},
    {"tag": "Management", "title": "Visibility of commitments", "text": "Pending-response visibility, target 100%."},
    {"tag": "Trust", "title": "People stay in control", "text": "Review rate and user satisfaction (target 4 out of 5 in a pilot)."},
]
COSTS = [
    ("Software and hosting", "Free: open-source tools, free demo hosting, Google APIs within quota, free AI model."),
    ("Set-up", "About 1 to 2 hours per person (assumption)."),
    ("Running", "Reviewing unsure emails; the KPIs page shows how many per 100."),
    ("Paid upgrade if needed", "A paid AI model costs a fraction of a penny per draft (assumption)."),
]
RISKS = [
    ("Wrong on real email (trained on synthetic data)", "Review Queue, confidence threshold, reasons, labels easy to remove"),
    ("An urgent email marked Low", "Priority rules tuned to catch High; High-priority recall tracked"),
    ("Privacy of email content", "Runs on the laptop; synthetic demo online; AI only on click"),
    ("Over-reliance on automation", "Drafts only; a person sends; the team lead sets the automation level"),
    ("Low adoption", "Co-design with users, a 30-minute training, team champions, visible quick wins"),
]
ROADMAP = [
    {"tag": "Phase 0 · done", "title": "Proof of concept", "kind": "key",
     "text": "Working prototype on synthetic data, measured against targets, online demo, 187 automated tests."},
    {"tag": "Phase 1 · 4 weeks", "title": "Pilot",
     "text": "5 volunteers with consent; one week without and one week with SmartInbox; interviews; "
             "measure time saved, satisfaction and real accuracy."},
    {"tag": "Phase 2 · 2 to 3 months", "title": "Team rollout",
     "text": "Shared review queue, sign-in, Outlook if needed, weekly KPI review, training and champions."},
    {"tag": "Phase 3", "title": "Scale or stop",
     "text": "Go or no-go on measured results against the targets; then retraining and governance."},
]
IMPLEMENTATION = [
    "**Change management:** present SmartInbox as an assistant, not a replacement; start with volunteers; share quick wins.",
    "**Data protection:** a data protection impact assessment and consent before any real email is used.",
    "**Ownership:** the team lead owns targets and the automation level; IT owns access; users own every reply.",
    "**Go or no-go rule:** roll out only if the pilot meets the High-priority recall and automation targets on real email.",
]

# ---------------------------------------------------------------------------------------------
# How the page maps to the brief
# ---------------------------------------------------------------------------------------------
BRIEF_MAP = [
    ("1. Understand the business landscape", "Landscape tab"),
    ("2. Engage with stakeholders", "Stakeholders tab (hypotheses, interview plan)"),
    ("3. Diagnose the AS-IS", "AS-IS tab: process map, pain points P1 to P6, waste"),
    ("4. Explore alternatives beyond automation", "Alternatives tab: 7 options, scoring, manual vs automated split"),
    ("5. Define the TO-BE blueprint", "TO-BE tab: process map, solution framework, integration scope"),
    ("6. Make informed technology choices", "Technology tab: selection matrix"),
    ("7. Apply a technology selection strategy", "Technology tab: five principles and the scale path"),
    ("8. Gen-AI as an enabler, not the decision-maker", "Technology tab: role of Gen-AI; Review Queue; drafts only"),
    ("9. Demonstrate business value", "Value tab, plus the KPIs & Insights page"),
    ("10. Build a proof of concept", "The other six pages of this app"),
]


def weighted_scores() -> list[dict]:
    """Alternatives with their weighted score (1 to 5), highest first."""
    weights = list(CRITERIA.values())
    rows = []
    for alt in ALTERNATIVES:
        row = {"Option": alt["Option"], "Type": alt["Type"]}
        row.update(dict(zip(CRITERIA, alt["Scores"])))
        row["Score"] = round(sum(w * s for w, s in zip(weights, alt["Scores"])), 2)
        row["Main trade-off"] = alt["Main trade-off"]
        rows.append(row)
    return sorted(rows, key=lambda r: r["Score"], reverse=True)
