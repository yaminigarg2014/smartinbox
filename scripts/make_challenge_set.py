"""Writes data/challenge_set.csv: 42 hand-written emails used ONLY for the final check.

These emails were written separately from the generator templates, in a
different style, with new senders and deliberately tricky wording. They were
written BEFORE the classifier rules were built and are never used for tuning.
Labels follow docs/labelling_rubric.md.

Run with:  python scripts/make_challenge_set.py
"""

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from smartinbox import config  # noqa: E402

W, FI, ME, PE, PR, CS = config.CATEGORIES
R, F, M, I, N = config.ACTIONS

# (sender name, sender email, subject, body, category, action, priority, why it is tricky)
EMAILS = [
    ("Rachel Adams", "rachel.adams@meridian.example", "Slide 7 wording",
     "Hey - for the Northpeak pitch, do you prefer 'transformation roadmap' or 'change plan' on slide 7? Either is fine by me, just pick one.",
     W, R, "Medium", "new colleague, casual tone"),
    ("Priya Raman", "priya.raman@meridian.example", "Board pack",
     "Alex, I need the client revenue summary for the board pack. Can you send it over before 3pm today? Thanks, Priya",
     W, R, "High", "VIP plus same-day deadline"),
    ("Facilities", "facilities@meridian.example", "Office closed on Friday",
     "The office will be closed this Friday for electrical works. Please work from home.",
     W, I, "Low", "notice, no reply"),
    ("Emma Walsh", "emma.walsh@brightwave.example", "Nudge: SOW comments",
     "Hi Alex, gentle nudge on the statement of work comments I sent over on Monday. Keen to get this moving.",
     W, F, "Medium", "follow-up without the word 'follow'"),
    ("Tom Becker", "tom.becker@meridian.example", "Re: thanks", "Got it, thanks!",
     W, N, "Low", "very short"),
    ("Jonas Weber", "jonas.weber@meridian.example", "Unhappy client",
     "Tallis called me directly - they're unhappy with the quality of the last deliverable and are threatening to pull the contract. What happened? Need your view.",
     W, R, "High", "escalation without the word 'escalate'"),
    ("Nina Petrova", "nina.petrova@meridian.example", "Cost centre code?",
     "Which cost centre should the Oakridge travel costs go against? The booking can't be processed without it.",
     FI, R, "Medium", "finance question with no invoice"),
    ("DataNest Billing", "billing@datanest.example", "Second notice - unpaid balance",
     "Our invoice INV-77120 remains unpaid 30 days after the due date. Please settle the outstanding balance of £4,200 to avoid suspension of your service.",
     FI, F, "High", "overdue without the word 'overdue'"),
    ("Payroll", "payroll-noreply@meridian.example", "Your tax document is available",
     "Your annual tax document is now available to download from the HR portal.",
     FI, I, "Low", "system notice"),
    ("CloudVault Billing", "billing@cloudvault.example", "Refund processed",
     "Your refund of £85.00 has been processed and should appear within 5 working days.",
     FI, N, "Low", "refund word overlaps support"),
    ("First Harbor Bank", "alerts@firstharbor-bank.example", "Login from a new device",
     "A sign-in to your business banking from a new device was detected in Madrid. If this wasn't you, contact us immediately.",
     FI, I, "Medium", "security alert"),
    ("Hannah Fischer", "hannah.fischer@oakridge.example", "Workshop dates",
     "We'd like to run the discovery workshop in early January. Which of the 6th, 7th or 9th suits your team?",
     ME, M, "Medium", "scheduling via a question"),
    ("Daniel Okafor", "daniel.okafor@northpeak.example", "Accepted: Northpeak QBR",
     "Daniel Okafor has accepted this invitation.",
     ME, N, "Low", "VIP but auto-response"),
    ("Daniel Okafor", "daniel.okafor@northpeak.example", "Need to move tomorrow's call",
     "Sorry Alex, I have a clash tomorrow at 11. Could we do 2pm instead? Please confirm today so I can tell my team.",
     ME, M, "High", "VIP plus same-day deadline"),
    ("Mei Lin", "mei.lin@meridian.example", "Dial-in details",
     "Dial-in for Thursday's session: room 4B or join online via the usual link.",
     ME, I, "Low", "logistics only"),
    ("Aisha Khan", "aisha.khan@meridian.example", "Invitation: Budget planning @ Wed 10:00",
     "You have been invited to Budget planning. Wednesday 10:00-11:00, Room 2A. Accept | Decline | Maybe",
     ME, M, "Medium", "finance word in a meeting invite"),
    ("Tom Becker", "tom.becker@meridian.example", "Canceled event: Weekly sync",
     "This event has been canceled and removed from your calendar.",
     ME, I, "Low", "US spelling of cancelled"),
    ("Leo Martins", "leo.martins@example.net", "Pub quiz team",
     "We're one short for the pub quiz on Thursday - you in?",
     PE, R, "Low", "casual personal question"),
    ("Jake Morgan", "jake.morgan@example.net", "School called",
     "School rang - Mia had an accident in PE and she's at A&E now with Sam. Can you call me back?",
     PE, R, "High", "emergency without 'hospital'"),
    ("Mum", "mum.morgan@example.net", "Flight details",
     "Our flight lands at 18:40 on Sunday, terminal 2. No need to pick us up, we'll get a taxi.",
     PE, I, "Low", "explicitly no action"),
    ("Sophie Turner", "sophie.turner@example.net", "Still need your address",
     "Still need your new address for the wedding invite when you get a sec!",
     PE, F, "Low", "personal chaser"),
    ("Chris Patel", "chris.patel@example.net", "Re: dinner", "Great night, thanks again!",
     PE, N, "Low", "very short"),
    ("ShopNest Deals", "deals@shopnest.example", "48 hours only: 60% off",
     "Our biggest sale of the year ends in 48 hours. Don't miss it. Unsubscribe",
     PR, N, "Low", "time pressure"),
    ("CoffeeCo Rewards", "rewards@coffeeco.example", "Important: action required on your rewards",
     "Your rewards points will expire unless you make a purchase this month. Visit any store to keep them. Unsubscribe",
     PR, N, "Low", "'important' and 'action required' in marketing"),
    ("Business Daily", "newsletter@bizdaily.example", "The Monday Briefing",
     "Today: markets rally, the rise of four-day weeks and five productivity tips. Read online | Unsubscribe",
     PR, I, "Low", "newsletter"),
    ("Luxe Store Events", "events@luxe-store.example", "Invitation: exclusive VIP preview evening",
     "You're invited to our VIP preview evening on Thursday. RSVP to reserve your spot.",
     PR, N, "Low", "marketing disguised as an invitation"),
    ("SmartPay", "marketing@smartpay.example", "Never miss a payment again",
     "Never miss a payment again. Try SmartPay free for 30 days.",
     PR, N, "Low", "finance words in marketing"),
    ("Olivia Grant", "olivia.grant@greenleaf-retail.example", "Wrong totals in report",
     "The totals in this month's sales report look wrong - the North region is counted twice. Could you look into it?",
     CS, R, "Medium", "customer problem"),
    ("Marcus Lee", "marcus.lee@harbourview.example", "Data missing",
     "All of our uploaded files from yesterday have disappeared from the portal. This is urgent, we have an audit tomorrow morning.",
     CS, R, "High", "urgent plus deadline"),
    ("Fatima Noor", "fatima.noor@silverline.example", "Third follow-up",
     "I have now chased this three times. If I don't hear back I'll be raising a formal complaint.",
     CS, F, "High", "escalation"),
    ("CloudVault Support", "support-noreply@cloudvault.example", "Case 55821: status changed to In progress",
     "Your case 55821 is now In progress. We'll update you when there is news.",
     CS, I, "Low", "case instead of ticket"),
    ("George Brown", "george.brown@kestrel-logistics.example", "Thanks, all working now",
     "Thanks for sorting the export issue, everything is working now.",
     CS, N, "Low", "customer thank-you"),
    ("Nadia Ruiz", "nadia.ruiz@pinecrest.example", "How do I add a new user?",
     "We've hired a new analyst. How do I give her access to the dashboard?",
     CS, R, "Medium", "unseen customer domain"),
    ("Olivia Grant", "olivia.grant@greenleaf-retail.example", "Training session for new staff",
     "Could you run a short training session for our new starters sometime next week? Let me know some times.",
     CS, M, "Medium", "support request that is a meeting"),
    ("Jordan Cole", "j.cole@vantage-consulting.example", "Partnership idea",
     "Would Meridian be interested in a joint bid for the council tender? Happy to share details if so.",
     W, R, "Medium", "unseen external sender"),
    ("IT Service Desk", "itdesk@meridian.example", "Password expiry notice",
     "Your network password expires in 10 days. You can change it at any time from the self-service portal.",
     W, I, "Low", "IT desk sender also sends support mail"),
    ("Accounts Payable", "accounts.payable@meridian.example", "Payment run cut-off today",
     "Please approve the three pending supplier invoices before 4pm today, otherwise they will miss this week's payment run.",
     FI, R, "High", "same-day deadline"),
    ("Aisha Khan", "aisha.khan@meridian.example", "Did the contract go out?",
     "Did the Brightwave contract get sent yesterday? Legal are asking.",
     W, F, "Medium", "chaser phrased as a question"),
    ("Ravi Menon", "ravi.menon@tallis-group.example", "Next steps",
     "Great session today. Shall we schedule a follow-up meeting in two weeks to review progress?",
     ME, M, "Medium", "'follow-up' used for a meeting"),
    ("Mum", "mum.morgan@example.net", "Sunday lunch?",
     "Are you coming for lunch on Sunday? Let me know what time works.",
     PE, M, "Low", "personal scheduling"),
    ("Carlos Diaz", "carlos.diaz@meridian.example", "Automatic reply: Away",
     "I'm on annual leave until 12 January. I will respond when I'm back.",
     W, N, "Low", "out-of-office without 'office'"),
    ("PrintHub Support", "help@printhub.example", "We've received your request",
     "Thanks for contacting PrintHub support. Your request has been logged as ticket #88412 and we aim to respond within 2 working days.",
     CS, I, "Low", "auto-acknowledgement"),
]


def main() -> None:
    out = config.CHALLENGE_CSV
    with out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["email_id", "sender_name", "sender_email", "subject", "body", "received_at",
                         "is_replied", "true_category", "true_action", "true_priority", "note"])
        for i, (name, email, subject, body, cat, action, prio, note) in enumerate(EMAILS, start=1):
            # Spread over the 2 days before the synthetic "now", in office hours.
            received = f"2026-12-0{2 + (i % 2)}T{8 + (i % 10):02d}:{(i * 7) % 60:02d}"
            writer.writerow([f"CHL-{i:03d}", name, email, subject, body, received, 0,
                             cat, action, prio, note])
    print(f"Saved {len(EMAILS)} challenge emails to {out}")


if __name__ == "__main__":
    main()
