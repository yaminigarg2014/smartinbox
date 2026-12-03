"""Synthetic email generator.

Creates a realistic but completely fictional inbox for "Alex Morgan", a client
services manager at the fictional firm Meridian Advisory. No real people,
companies or email addresses are used: every domain ends in ".example" or is
"example.net"/"example.org", which are reserved for documentation.

How it works
------------
1. About 80 hand-written TEMPLATES describe typical emails (one category and
   one action each).
2. Each template is filled in many times with random names, projects, amounts,
   dates, greetings, typos and optional "urgent"/"deadline" sentences.
3. The TRUE priority is worked out from a written rubric (see
   `truth_priority` and docs/labelling_rubric.md), never from the model.
4. Templates (not individual emails) are split into train and test, so the
   model is always tested on wording it has never seen. This stops the
   accuracy figures from being unrealistically high.

Run it with:  python -m smartinbox.data_generator
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta

import pandas as pd

from smartinbox import config

# ---------------------------------------------------------------------------
# Who sends the emails (all fictional)
# ---------------------------------------------------------------------------
SENDER_POOLS: dict[str, list[tuple[str, str]]] = {
    "colleague": [
        ("Priya Raman", "priya.raman@meridian.example"),  # CEO (VIP)
        ("Tom Becker", "tom.becker@meridian.example"),
        ("Aisha Khan", "aisha.khan@meridian.example"),
        ("Liam O'Connor", "liam.oconnor@meridian.example"),
        ("Mei Lin", "mei.lin@meridian.example"),
        ("Carlos Diaz", "carlos.diaz@meridian.example"),
        ("Sara Novak", "sara.novak@meridian.example"),
        ("Jonas Weber", "jonas.weber@meridian.example"),  # Director (VIP)
    ],
    "client": [
        ("Daniel Okafor", "daniel.okafor@northpeak.example"),  # key client (VIP)
        ("Emma Walsh", "emma.walsh@brightwave.example"),
        ("Ravi Menon", "ravi.menon@tallis-group.example"),
        ("Hannah Fischer", "hannah.fischer@oakridge.example"),
    ],
    "internal_comms": [
        ("Meridian Communications", "comms@meridian.example"),
        ("HR Team", "hr@meridian.example"),
    ],
    "finance_internal": [
        ("Nina Petrova", "nina.petrova@meridian.example"),
        ("Accounts Payable", "accounts.payable@meridian.example"),
    ],
    "finance_system": [
        ("Finance System", "finance-noreply@meridian.example"),
        ("Payroll", "payroll-noreply@meridian.example"),
    ],
    "vendor_billing": [
        ("CloudVault Billing", "billing@cloudvault.example"),
        ("PrintHub Accounts", "accounts@printhub.example"),
        ("OfficeLine Invoices", "invoices@officeline.example"),
    ],
    "bank": [("First Harbor Bank", "alerts@firstharbor-bank.example")],
    "calendar": [
        ("Tom Becker", "tom.becker@meridian.example"),
        ("Aisha Khan", "aisha.khan@meridian.example"),
        ("Mei Lin", "mei.lin@meridian.example"),
        ("Priya Raman", "priya.raman@meridian.example"),
    ],
    "family": [
        ("Mum", "mum.morgan@example.net"),
        ("Jake Morgan", "jake.morgan@example.net"),
    ],
    "friend": [
        ("Sophie Turner", "sophie.turner@example.net"),
        ("Chris Patel", "chris.patel@example.net"),
        ("Leo Martins", "leo.martins@example.net"),
    ],
    "marketing": [
        ("ShopNest Deals", "deals@shopnest.example"),
        ("TravelWise", "offers@travelwise.example"),
        ("TechGear Weekly", "newsletter@techgear.example"),
        ("FitLife", "promos@fitlife.example"),
        ("BookBarn", "news@bookbarn.example"),
    ],
    "customer": [
        ("Olivia Grant", "olivia.grant@greenleaf-retail.example"),
        ("Marcus Lee", "marcus.lee@harbourview.example"),
        ("Fatima Noor", "fatima.noor@silverline.example"),
        ("George Brown", "george.brown@kestrel-logistics.example"),
    ],
    "support_system": [
        ("CloudVault Support", "support-noreply@cloudvault.example"),
        ("IT Service Desk", "itdesk@meridian.example"),
    ],
}

# How each pool greets and signs off.
POOL_STYLE = {
    "colleague": "person", "client": "person", "finance_internal": "person",
    "customer": "person", "family": "family", "friend": "friend",
    "calendar": "person", "vendor_billing": "company", "internal_comms": "company",
    "finance_system": "system", "bank": "system", "support_system": "system",
    "marketing": "marketing",
}


# ---------------------------------------------------------------------------
# Email templates
# ---------------------------------------------------------------------------
@dataclass
class Template:
    tid: str
    category: str
    action: str
    subjects: list[str]
    body: str
    pool: str
    deadline: str | None = None  # None, "optional", "soon" or "later"
    can_urgent: bool = False  # generator may add "urgent" wording
    flags: set[str] = field(default_factory=set)  # always-present truth flags
    casual: bool = False  # low-stakes social message
    ambiguous: bool = False  # deliberately hard / overlaps another category


R, F, M, I, N = config.ACTIONS  # short aliases for the five actions

TEMPLATES: list[Template] = [
    # ----------------------------- WORK ---------------------------------
    Template("W01", "Work", R, ["Quick question on {project}", "Latest {project} slides?"],
             "Could you send me the latest version of the {project} slides? I want to review them before I meet {client}.",
             "colleague", deadline="optional"),
    Template("W02", "Work", R, ["Approval needed: {project} budget", "{project} budget - need your OK"],
             "I need your approval on the revised budget for {project} ({amount}). Can you confirm you are happy with it?",
             "colleague", deadline="optional", can_urgent=True),
    Template("W03", "Work", F, ["Following up: {project} report", "Re: {project} report"],
             "Just following up on my earlier note about the {project} report. Have you had a chance to look at it yet?",
             "colleague", deadline="optional"),
    Template("W04", "Work", I, ["{project} weekly status update", "Status: {project} week {week}"],
             "Here is this week's status for {project}: design is complete and testing starts on {day}. No action needed from you.",
             "colleague"),
    Template("W05", "Work", I, ["FYI: client feedback on {project}", "Feedback from {client}"],
             "Sharing the feedback {client} gave us on {project}, for your information. Overall they were positive about the timeline.",
             "colleague", ambiguous=True),
    Template("W06", "Work", R, ["Can you review my draft proposal?", "Draft proposal for {client}"],
             "I've attached my draft proposal for {client}. Could you review it and let me know your comments?",
             "colleague", deadline="optional"),
    Template("W07", "Work", N, ["Thanks for the help", "Thank you!"],
             "Thanks for helping me with the {project} analysis yesterday. Much appreciated!",
             "colleague"),
    Template("W08", "Work", F, ["Reminder: timesheets still pending", "Timesheet reminder"],
             "Reminder that this month's timesheets are still pending from your team. Please make sure they are submitted.",
             "internal_comms", deadline="optional"),
    Template("W09", "Work", R, ["Staffing for {project}", "Capacity next month?"],
             "Do you have capacity to take on the {client} workstream next month? Let me know so I can plan staffing.",
             "colleague", deadline="optional"),
    Template("W10", "Work", I, ["Policy update: remote working guidelines", "New travel policy"],
             "Please note the updated guidelines are now available on the intranet. They take effect from {date}.",
             "internal_comms"),
    Template("W11", "Work", R, ["Client escalation - {client}", "Escalation: {project} delays"],
             "{client} has raised serious concerns about delays on {project} and wants a call with you. Can you advise how we respond?",
             "colleague", flags={"escalation"}),
    Template("W12", "Work", F, ["Pending: sign-off on {project} scope", "Still waiting on scope sign-off"],
             "We are still waiting for your sign-off on the {project} scope document. The team cannot start until it is approved.",
             "client", deadline="optional", can_urgent=True),
    Template("W13", "Work", I, ["Notes from the {project} workshop", "{project} workshop write-up"],
             "Attached are the notes from yesterday's workshop. The key decisions are summarised on page one.",
             "colleague"),
    Template("W14", "Work", R, ["Need your input on hiring", "Analyst candidates"],
             "We have two final candidates for the analyst role. Which one would you prefer we make an offer to?",
             "colleague", deadline="optional"),
    Template("W15", "Work", N, ["Out of office: {sender_first}", "Automatic reply: {project}"],
             "I am out of the office until {day} with limited access to email. For urgent matters please contact {colleague}.",
             "colleague", ambiguous=True),
    Template("W16", "Work", R, ["{project} numbers look off", "Check tab 3 please"],
             "The numbers in tab 3 don't match the summary. Can you check them before we send the pack to {client}?",
             "client", deadline="optional", can_urgent=True),
    # ----------------------------- FINANCE ------------------------------
    Template("F01", "Finance", R, ["Invoice {inv} awaiting your approval", "Approval required: {inv}"],
             "Invoice {inv} from {vendor} for {amount} is awaiting your approval in the finance system. Please approve or reject it.",
             "finance_internal", deadline="optional"),
    Template("F02", "Finance", F, ["OVERDUE: Invoice {inv}", "Payment overdue - {inv}"],
             "Our records show invoice {inv} for {amount} is now {n} days overdue. Please arrange payment or tell us if there is an issue.",
             "vendor_billing", flags={"overdue"}),
    Template("F03", "Finance", I, ["Your monthly statement is ready", "Statement available"],
             "Your statement for the account ending {last4} is now available in online banking.",
             "bank"),
    Template("F04", "Finance", N, ["Payment received - thank you", "Payment confirmation {inv}"],
             "We have received your payment of {amount} for invoice {inv}. Thank you.",
             "vendor_billing"),
    Template("F05", "Finance", R, ["Expense claim {exp} query", "Question about claim {exp}"],
             "Your expense claim {exp} includes a receipt for {amount} without a description. Can you tell us what it was for?",
             "finance_internal", deadline="optional"),
    Template("F06", "Finance", I, ["Payslip for {month} available", "Your {month} payslip"],
             "Your payslip for {month} is now available on the HR portal.",
             "finance_system"),
    Template("F07", "Finance", R, ["Q{q} forecast - your numbers", "Budget pack Q{q}"],
             "Please send your team's forecast numbers for Q{q} so we can complete the budget pack.",
             "finance_internal", deadline="optional", can_urgent=True),
    Template("F08", "Finance", F, ["Final reminder: expense report", "Expense report past due"],
             "This is a final reminder that your expense report for {month} is past due. Please submit it as soon as possible.",
             "finance_internal", flags={"overdue"}),
    Template("F09", "Finance", I, ["Purchase order {po} created", "PO {po} sent to {vendor}"],
             "Purchase order {po} for {amount} has been created and sent to {vendor}.",
             "finance_system"),
    Template("F10", "Finance", R, ["Change of bank details", "Updated remittance details"],
             "We have changed our bank details. Please confirm you will update your records before the next payment run.",
             "vendor_billing"),
    Template("F11", "Finance", N, ["Receipt for your subscription", "Your receipt from {vendor}"],
             "Thanks for your payment of {amount}. This email is your receipt.",
             "vendor_billing", ambiguous=True),
    Template("F12", "Finance", I, ["Unusual card activity detected", "Security alert on your card"],
             "We noticed an unusual transaction of {amount} on your corporate card. If this was you, no further action is needed.",
             "bank", flags={"security"}, ambiguous=True),
    Template("F13", "Finance", R, ["Refund approval for {client}", "Can you approve this refund?"],
             "{client} asked for a refund of {amount}. Can you approve it so we can process it this week?",
             "finance_internal", deadline="optional", ambiguous=True),
    # ----------------------------- MEETINGS -----------------------------
    Template("M01", "Meetings", M, ["Invitation: {project} kick-off @ {day} {time}", "Invitation: {project} planning"],
             "You have been invited to the {project} kick-off on {day} at {time}. Please accept or decline the invitation.",
             "calendar"),
    Template("M02", "Meetings", M, ["Can we meet this week?", "30 mins this week?"],
             "Are you free for 30 minutes this week to talk about {project}? Let me know what times suit you.",
             "colleague", can_urgent=True),
    Template("M03", "Meetings", M, ["Reschedule: {project} review", "Moving our {project} review"],
             "Something has come up and I need to move our {project} review. Would {day} at {time} work instead?",
             "client", deadline="optional"),
    Template("M04", "Meetings", N, ["Accepted: {project} sync", "Accepted: {project} weekly"],
             "{sender_name} has accepted this invitation.",
             "calendar"),
    Template("M05", "Meetings", N, ["Declined: team lunch", "Declined: {project} sync"],
             "{sender_name} has declined this invitation.",
             "calendar"),
    Template("M06", "Meetings", I, ["Updated agenda for {day}'s meeting", "Agenda: {project} review"],
             "Please find the updated agenda for {day}'s meeting attached. We will cover the {project} timeline first.",
             "colleague"),
    Template("M07", "Meetings", M, ["Call with {client} next week", "Availability for a call"],
             "{client} would like a call next week. Could you share two or three slots when you are available?",
             "client", deadline="optional"),
    Template("M08", "Meetings", M, ["Call to discuss invoice {inv}", "Quick call about {inv}?"],
             "Could we set up a short call to go through invoice {inv}? I have a few questions about the line items.",
             "client", ambiguous=True),
    Template("M09", "Meetings", I, ["Notes: {project} sync", "Summary of today's {project} sync"],
             "Notes from today's {project} sync are below. The next meeting is on {day} at {time}.",
             "colleague", ambiguous=True),
    Template("M10", "Meetings", M, ["Room booking for {day} workshop", "Can you book a room?"],
             "Can you book a meeting room for the {project} workshop on {day} at {time} for eight people?",
             "colleague", deadline="optional"),
    Template("M11", "Meetings", M, ["Quarterly review - pick a date", "Your quarterly review"],
             "Please pick a date for your quarterly review. The options are {day}, {day2} or {day3}.",
             "colleague"),
    Template("M12", "Meetings", I, ["Reminder: {project} sync at {time}", "Starting soon: {project} sync"],
             "This is a reminder that the {project} sync starts at {time} today. The dial-in details are in the invite.",
             "calendar"),
    Template("M13", "Meetings", I, ["Cancelled: {project} review on {day}", "{project} review cancelled"],
             "The {project} review on {day} has been cancelled. I will send a new invite once we have the data.",
             "colleague"),
    Template("M14", "Meetings", M, ["Coffee catch-up?", "Lunch next week?"],
             "Fancy a coffee catch-up next week? Let me know a day that works for you.",
             "colleague", casual=True),
    # ----------------------------- PERSONAL -----------------------------
    Template("P01", "Personal", R, ["Dinner on Saturday?", "Saturday plans"],
             "Are you free for dinner on Saturday? I'm thinking of trying the new place near the station.",
             "friend", casual=True),
    Template("P02", "Personal", R, ["Please call me", "Call me when you can"],
             "Please call me as soon as you can. Dad has been taken to hospital - nothing too serious but I'd like to talk.",
             "family", flags={"emergency"}, ambiguous=True),
    Template("P03", "Personal", I, ["Photos from the weekend", "Pics!"],
             "Here are the photos from the weekend! Hope you had as much fun as we did.",
             "friend"),
    Template("P04", "Personal", R, ["Birthday present for Mum", "Mum's birthday"],
             "What should we get Mum for her birthday? Let me know your ideas so I can order something.",
             "family", deadline="optional"),
    Template("P05", "Personal", N, ["Thanks!", "Thank you so much"],
             "Thanks for the lovely present, it was really thoughtful of you.",
             "friend"),
    Template("P06", "Personal", F, ["Did you see my message?", "Holiday deposit"],
             "Did you get my message about the holiday booking? We still need to pay the deposit.",
             "friend", deadline="optional"),
    Template("P07", "Personal", I, ["Football this Sunday", "Five-a-side this week"],
             "Just letting you know football is on this Sunday at 10am at the usual pitch.",
             "friend"),
    Template("P08", "Personal", R, ["Can you help me move?", "Moving day help"],
             "I'm moving flat on {day}. Any chance you could help for a couple of hours?",
             "friend", casual=True),
    Template("P09", "Personal", R, ["Wedding RSVP", "Are you coming to the wedding?"],
             "Please let us know if you can come to the wedding on {date}. We need final numbers soon.",
             "friend", deadline="later"),
    Template("P10", "Personal", M, ["Catch-up call this weekend?", "Video call Sunday?"],
             "Shall we do a video call this weekend? Tell me what time suits you.",
             "family", casual=True),
    Template("P11", "Personal", I, ["The recipe you asked for", "That pasta recipe"],
             "Here's the recipe you asked for. Go easy on the chilli!",
             "friend"),
    # ----------------------------- PROMOTIONS ---------------------------
    Template("PR01", "Promotions", N, ["{percent}% off everything this weekend", "Weekend sale: {percent}% off"],
             "Enjoy {percent}% off everything this weekend only. Shop now before your favourites sell out.",
             "marketing"),
    Template("PR02", "Promotions", N, ["URGENT: your exclusive offer expires today", "Act now - offer ends today"],
             "Your exclusive member discount expires today. Don't miss out - claim it now!",
             "marketing", ambiguous=True),
    Template("PR03", "Promotions", N, ["Last chance: free delivery ends at midnight", "Free delivery ends tonight"],
             "Free delivery on all orders ends at midnight. Order now to save.",
             "marketing"),
    Template("PR04", "Promotions", I, ["Your weekly tech digest", "This week in tech"],
             "Here are this week's top stories: new laptops, AI tools for small business and the best budget phones.",
             "marketing"),
    Template("PR05", "Promotions", N, ["New arrivals picked for you", "Fresh picks for you"],
             "We've picked some new arrivals we think you'll love. Take a look today.",
             "marketing"),
    Template("PR06", "Promotions", N, ["Flash sale: flights to {city} from {price}", "Fly to {city} for less"],
             "Flash sale! Return flights to {city} from just {price}. Limited seats available.",
             "marketing"),
    Template("PR07", "Promotions", N, ["You left something in your basket", "Still thinking it over?"],
             "You left items in your basket. Complete your order now and get 10% off.",
             "marketing"),
    Template("PR08", "Promotions", N, ["Webinar: the future of AI in finance", "Free webinar invitation"],
             "Join our free webinar on how AI is changing finance teams. Register today to save your seat.",
             "marketing", ambiguous=True),
    Template("PR09", "Promotions", N, ["Members earn double points this month", "Double points are back"],
             "This month members earn double points on every purchase. Start shopping to collect yours.",
             "marketing"),
    Template("PR10", "Promotions", I, ["{brand} newsletter - {month} edition", "Your {month} newsletter"],
             "Welcome to our {month} newsletter: product news, customer stories and upcoming events.",
             "marketing"),
    Template("PR11", "Promotions", N, ["How did we do? Rate order {order}", "Tell us about your order"],
             "Thanks for your recent order {order}. Tell us how we did and get entered into our prize draw.",
             "marketing", ambiguous=True),
    Template("PR12", "Promotions", N, ["Final hours! Black Friday deals", "Black Friday ends soon"],
             "These Black Friday deals end in a few hours. Up to {percent}% off top brands.",
             "marketing"),
    Template("PR13", "Promotions", N, ["Your free trial is ending - upgrade now", "Upgrade to Premium"],
             "Your free trial ends soon. Upgrade to Premium today and get your first month half price.",
             "marketing", ambiguous=True),
    Template("PR14", "Promotions", N, ["Recommended reads for you", "Books we think you'll like"],
             "Based on your recent browsing, here are some books we think you'll enjoy.",
             "marketing"),
    # ----------------------------- CUSTOMER SUPPORT ---------------------
    Template("CS01", "Customer Support", R, ["Unable to log in to the client portal", "Login problem"],
             "Since this morning I cannot log in to the client portal. It says my password is invalid. Can you help?",
             "customer", deadline="optional", can_urgent=True),
    Template("CS02", "Customer Support", R, ["Very disappointed with the service", "Complaint - no response"],
             "This is the third time I've raised this issue and nobody has replied. I am very disappointed and will escalate this if it isn't resolved.",
             "customer", flags={"escalation"}),
    Template("CS03", "Customer Support", R, ["Charged twice for invoice {inv}", "Duplicate charge on {inv}"],
             "I've been charged twice for invoice {inv} ({amount}). Please refund the duplicate payment.",
             "customer", can_urgent=True, ambiguous=True),
    Template("CS04", "Customer Support", I, ["Ticket {ticket} has been updated", "Update on ticket {ticket}"],
             "Your ticket {ticket} has been updated by the support team. Reply to this email to add comments.",
             "support_system"),
    Template("CS05", "Customer Support", N, ["Ticket {ticket} resolved", "Ticket {ticket} closed"],
             "We have marked ticket {ticket} as resolved. If the problem comes back, reply to reopen it.",
             "support_system"),
    Template("CS06", "Customer Support", R, ["How do I export the monthly report?", "Export to Excel?"],
             "How do I export the monthly report to Excel? I couldn't find the option anywhere.",
             "customer", deadline="optional"),
    Template("CS07", "Customer Support", F, ["Any update on my request?", "Chasing ticket {ticket}"],
             "I contacted you last week about ticket {ticket} but haven't heard back. Is there an update?",
             "customer", deadline="optional"),
    Template("CS08", "Customer Support", R, ["Feature request: bulk upload", "Uploading several files"],
             "Is it possible to upload several files at once? It would save my team a lot of time.",
             "customer"),
    Template("CS09", "Customer Support", R, ["System down - cannot process orders", "Platform outage"],
             "Your platform has been down for an hour and we cannot process any orders. This is critical for us, please respond immediately.",
             "customer", flags={"urgent"}),
    Template("CS10", "Customer Support", F, ["Waiting for your confirmation on ticket {ticket}", "Please confirm the fix"],
             "We are waiting for your confirmation that the fix for ticket {ticket} works. The ticket will close automatically in 3 days.",
             "support_system"),
    Template("CS11", "Customer Support", I, ["Scheduled maintenance on {day}", "Planned downtime {day}"],
             "Our service will be unavailable on {day} from 22:00 to 23:00 for planned maintenance.",
             "support_system"),
    Template("CS12", "Customer Support", R, ["Cancel my subscription", "Cancellation request"],
             "Please cancel my subscription at the end of this month and confirm by email.",
             "customer", ambiguous=True),
    Template("CS13", "Customer Support", M, ["Request for a demo call", "Can you show my team the dashboard?"],
             "Could we book a call so you can show my team how the dashboard works?",
             "customer", ambiguous=True),
]

# Share of emails per category (realistic imbalance, roughly sums to 1).
CATEGORY_SHARE = {
    "Work": 0.25, "Promotions": 0.25, "Meetings": 0.15,
    "Customer Support": 0.13, "Finance": 0.12, "Personal": 0.10,
}

# ---------------------------------------------------------------------------
# Random building blocks
# ---------------------------------------------------------------------------
PROJECTS = ["Atlas", "Horizon", "Bluebird", "Phoenix", "Northstar", "Cobalt", "Evergreen", "Summit"]
CLIENTS = ["Northpeak", "Brightwave", "Tallis Group", "Oakridge Partners", "Greenleaf Retail"]
VENDORS = ["CloudVault", "PrintHub", "OfficeLine", "DataNest"]
CITIES = ["Lisbon", "Rome", "Dublin", "Prague", "Barcelona", "Vienna"]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
COLLEAGUE_NAMES = ["Tom Becker", "Aisha Khan", "Mei Lin", "Carlos Diaz"]

SOON_DEADLINES = [
    "Please reply by end of day today.",
    "I need this by tomorrow morning.",
    "Could you get back to me within 24 hours?",
    "We need an answer today if possible.",
    "Please confirm by EOD.",
]
LATER_DEADLINES = [
    "Please let me know by {day}.",
    "Any time before {date} is fine.",
    "No rush - by the end of next week is fine.",
]
URGENT_SENTENCES = [
    "This is urgent, please treat it as a priority.",
    "Need this ASAP please.",
    "It's quite urgent.",
]


def truth_priority(category: str, action: str, flags: set[str], casual: bool) -> str:
    """The labelling rubric: how the TRUE priority of a synthetic email is set.

    This is written down in docs/labelling_rubric.md. The model never sees
    these flags; it has to infer priority from the email text.
    """
    needs_response = action in config.ACTIONS_NEEDING_RESPONSE
    if category == "Promotions":
        return "Low"  # marketing is never important, whatever it claims
    if flags & {"escalation", "overdue", "emergency"}:
        return "High"
    if category == "Personal":
        # Personal mail is Low unless something makes it time-sensitive.
        return "Medium" if flags & {"deadline_soon", "urgent"} else "Low"
    if needs_response and flags & {"deadline_soon", "urgent", "vip"}:
        return "High"
    if needs_response and casual:
        return "Low"
    if needs_response:
        return "Medium"
    if flags & {"urgent", "security"}:
        return "Medium"  # important to read, even though no reply is needed
    return "Low"


def _random_date_text(rng: random.Random) -> str:
    return f"{rng.randint(1, 28)} {rng.choice(MONTHS)}"


def _slots(rng: random.Random, sender_name: str) -> dict[str, str]:
    """Random values for the {placeholders} in templates."""
    days = rng.sample(WEEKDAYS, 3)
    return {
        "project": rng.choice(PROJECTS),
        "client": rng.choice(CLIENTS),
        "vendor": rng.choice(VENDORS),
        "amount": f"£{rng.randint(120, 48000):,}",
        "inv": f"INV-{rng.randint(10000, 99999)}",
        "po": f"PO-{rng.randint(1000, 9999)}",
        "exp": f"EXP-{rng.randint(1000, 9999)}",
        "ticket": f"#{rng.randint(10000, 99999)}",
        "order": f"#A{rng.randint(1000, 9999)}",
        "last4": f"{rng.randint(1000, 9999)}",
        "month": rng.choice(MONTHS),
        "q": str(rng.randint(1, 4)),
        "n": str(rng.randint(7, 45)),
        "week": str(rng.randint(2, 30)),
        "day": days[0], "day2": days[1], "day3": days[2],
        "date": _random_date_text(rng),
        "time": rng.choice(["09:30", "10:00", "11:00", "14:00", "15:30", "16:00"]),
        "percent": str(rng.choice([20, 25, 30, 40, 50])),
        "city": rng.choice(CITIES),
        "price": f"£{rng.choice([39, 49, 59, 79, 99])}",
        "colleague": rng.choice(COLLEAGUE_NAMES),
        "brand": sender_name.split()[0],
        "sender_name": sender_name,
        "sender_first": sender_name.split()[0],
    }


def _add_typos(text: str, rng: random.Random, count: int) -> str:
    """Swap two neighbouring letters in a few longer words (realistic noise)."""
    words = text.split(" ")
    candidates = [i for i, w in enumerate(words) if len(w) > 5 and w.isalpha()]
    for i in rng.sample(candidates, min(count, len(candidates))):
        w = words[i]
        p = rng.randint(1, len(w) - 3)
        words[i] = w[:p] + w[p + 1] + w[p] + w[p + 2:]
    return " ".join(words)


def _compose_body(t: Template, main: str, extra: list[str], sender_name: str,
                  rng: random.Random) -> str:
    """Wrap the main text with a greeting, extra sentences and a sign-off."""
    style = POOL_STYLE[t.pool]
    first = sender_name.split()[0]
    greeting = {
        "person": rng.choice(["Hi Alex,", "Hello Alex,", "Alex,", "Hi Alex,", ""]),
        "family": rng.choice(["Hi love,", "Alex,", "Hi Alex,"]),
        "friend": rng.choice(["Hey Alex!", "Hi Alex,", "Hey,", ""]),
        "company": rng.choice(["Dear Alex Morgan,", "Hello,", "Dear customer,"]),
        "system": "",
        "marketing": rng.choice(["Hi there,", "Hello Alex,", ""]),
    }[style]
    signoff = {
        "person": rng.choice([f"Best,\n{first}", f"Thanks,\n{first}", f"Cheers,\n{first}",
                              f"Kind regards,\n{sender_name}"]),
        "family": rng.choice([f"Love,\n{first}", f"{first} x", "Speak soon"]),
        "friend": rng.choice([f"{first}", f"Cheers, {first}", "See ya"]),
        "company": rng.choice([f"Regards,\n{sender_name}", "Kind regards,\nThe Accounts Team"]),
        "system": "This is an automated message. Please do not reply directly.",
        "marketing": "",
    }[style]
    if style == "marketing" and rng.random() < 0.8:
        signoff = (f"You are receiving this email because you signed up at {first}. "
                   "Unsubscribe | Manage preferences")
    parts = [p for p in [greeting, " ".join([main] + extra), signoff] if p]
    return "\n\n".join(parts)


def generate_emails(n: int = config.SYNTHETIC_EMAIL_COUNT, seed: int = config.RANDOM_SEED,
                    now: datetime = config.SYNTHETIC_NOW) -> pd.DataFrame:
    """Create the synthetic inbox as a pandas DataFrame (same seed = same data)."""
    rng = random.Random(seed)

    # 1) Decide which templates are kept back for testing (per category).
    split_of: dict[str, str] = {}
    for cat in config.CATEGORIES:
        ids = sorted(t.tid for t in TEMPLATES if t.category == cat)
        rng.shuffle(ids)
        n_test = max(1, round(len(ids) * config.TEST_TEMPLATE_SHARE))
        for i, tid in enumerate(ids):
            split_of[tid] = "test" if i < n_test else "train"

    # 2) Decide how many emails each template produces.
    plan: list[Template] = []
    for cat, share in CATEGORY_SHARE.items():
        cat_templates = [t for t in TEMPLATES if t.category == cat]
        target = round(n * share)
        for i in range(target):
            plan.append(cat_templates[i % len(cat_templates)])
    rng.shuffle(plan)

    rows = []
    for idx, t in enumerate(plan, start=1):
        sender_name, sender_email = rng.choice(SENDER_POOLS[t.pool])
        s = _slots(rng, sender_name)
        flags = set(t.flags)
        if sender_email in config.DEFAULT_VIP_SENDERS:
            flags.add("vip")

        subject = rng.choice(t.subjects).format(**s)
        main = t.body.format(**s)
        extra: list[str] = []

        # Optional deadline sentence.
        kind = t.deadline
        if kind == "optional":
            kind = None if rng.random() > 0.4 else ("soon" if rng.random() < 0.6 else "later")
        if kind == "soon":
            extra.append(rng.choice(SOON_DEADLINES))
            flags.add("deadline_soon")
        elif kind == "later":
            extra.append(rng.choice(LATER_DEADLINES).format(**s))

        # Optional urgency wording.
        if t.can_urgent and rng.random() < 0.2:
            flags.add("urgent")
            if rng.random() < 0.5:
                subject = "URGENT: " + subject
            else:
                extra.append(rng.choice(URGENT_SENTENCES))

        body = _compose_body(t, main, extra, sender_name, rng)

        # Realistic noise.
        if rng.random() < 0.12:
            body = _add_typos(body, rng, rng.randint(1, 2))
        if t.pool in {"colleague", "client", "customer", "friend", "family"} and rng.random() < 0.15:
            subject = "Re: " + subject
        elif t.category == "Work" and rng.random() < 0.05:
            subject = "Fwd: " + subject
            body = ("---------- Forwarded message ---------\n"
                    f"From: {rng.choice(COLLEAGUE_NAMES)}\n\n" + body)
        if rng.random() < 0.08:
            subject = subject.lower()

        # When it arrived (work mail in office hours, other mail any time).
        days_ago = rng.uniform(0, config.SYNTHETIC_DAYS)
        received = now - timedelta(days=days_ago)
        if t.category in {"Work", "Finance", "Meetings", "Customer Support"}:
            received = received.replace(hour=rng.randint(8, 18))
        received = received.replace(minute=rng.randint(0, 59), second=0, microsecond=0)
        if received >= now:
            received = now - timedelta(minutes=rng.randint(5, 300))

        # Has Alex already replied? (Only matters for emails needing a response.)
        replied = False
        if t.action in config.ACTIONS_NEEDING_RESPONSE:
            age_hours = (now - received).total_seconds() / 3600
            p = 0.6 if age_hours > 48 else 0.35 if age_hours > 12 else 0.1
            replied = rng.random() < p

        rows.append({
            "email_id": f"SYN-{idx:04d}",
            "template_id": t.tid,
            "split": split_of[t.tid],
            "sender_name": sender_name,
            "sender_email": sender_email,
            "subject": subject,
            "body": body,
            "received_at": received.isoformat(timespec="minutes"),
            "is_replied": int(replied),
            "true_category": t.category,
            "true_action": t.action,
            "true_priority": truth_priority(t.category, t.action, flags, t.casual),
            "flags": ";".join(sorted(flags)),
            "ambiguous": int(t.ambiguous),
        })

    df = pd.DataFrame(rows).sort_values("received_at", ascending=False).reset_index(drop=True)
    return df


# Placeholder pattern used by tests: every {slot} in the templates must be known.
SLOT_PATTERN = re.compile(r"{(\w+)}")

# Columns that hold the "answers". They are never loaded into the app database.
TRUTH_COLUMNS = ["true_category", "true_action", "true_priority", "flags", "ambiguous", "template_id"]


def summary(df: pd.DataFrame) -> str:
    """Short text report of the dataset's make-up (used for data checks)."""
    lines = [f"Emails: {len(df)}  (train {sum(df.split == 'train')}, test {sum(df.split == 'test')})"]
    for col in ["true_category", "true_priority", "true_action"]:
        shares = df[col].value_counts(normalize=True).round(3).to_dict()
        lines.append(f"{col}: {shares}")
    lines.append(f"Ambiguous emails: {df.ambiguous.mean():.1%}")
    return "\n".join(lines)


def main() -> None:
    config.DATA_DIR.mkdir(exist_ok=True)
    df = generate_emails()
    df.to_csv(config.SYNTHETIC_CSV, index=False)
    print(f"Saved {len(df)} synthetic emails to {config.SYNTHETIC_CSV}")
    print(summary(df))


if __name__ == "__main__":
    main()

