"""Suggested replies (always a DRAFT for a person to edit – never sent).

The suggestion is built from simple templates chosen by the email's action
and category. It works offline, costs nothing and is predictable.

Extension point (not built): a large-language-model provider could be added
by writing another function with the same signature as `suggest_reply` and
choosing it in the app. If you do this, remember that email text is
untrusted input, so the model's output must only ever be shown as a draft.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta

import pandas as pd

from smartinbox import config
from smartinbox.text_utils import clean_subject, is_noreply

_TEAM_WORDS = re.compile(r"\b(team|billing|accounts|support|desk|system|payroll|bank|"
                         r"communications|invoices|deals|weekly|store|rewards)\b", re.IGNORECASE)

REPLY_LINES = {
    "Work": "Thanks for this. I'll look into it and come back to you by {due}.",
    "Finance": "Thanks. I'll check the details with the finance team and confirm by {due}.",
    "Meetings": "Thanks for getting in touch. I'll check my diary and confirm by {due}.",
    "Personal": "Thanks for your message! Let me check and I'll get back to you soon.",
    "Customer Support": ("Thank you for letting us know, and sorry for the trouble. I've logged this "
                         "with the team and will update you by {due}."),
    "Promotions": "Thanks for the information.",
}
FOLLOW_UP_LINE = "Thanks for the reminder, and sorry for the delay. I'm on it and will send an update by {due}."
MEETING_LINE = "Happy to meet. I'm available on {slot1} or {slot2}. Let me know which suits you best."


def greeting_name(sender_name: str, sender_email: str) -> str:
    """First name for a person, 'there' for teams and automated senders."""
    name = (sender_name or "").strip()
    if not name or is_noreply(sender_email) or _TEAM_WORDS.search(name):
        return "there"
    return name.split()[0]


def format_due(due, now: datetime | None = None) -> str:
    """'end of today', 'tomorrow at 10:00' or 'Friday 5 Dec at 17:00'."""
    if due is None or due is pd.NaT or (isinstance(due, float) and due != due):
        return "the end of the week"
    due = pd.Timestamp(due).to_pydatetime()
    now = now or datetime.now()
    if due.date() == now.date():
        return f"today at {due:%H:%M}"
    if due.date() == (now + timedelta(days=1)).date():
        return f"tomorrow at {due:%H:%M}"
    return f"{due:%A} {due.day} {due:%b} at {due:%H:%M}"


def next_working_slots(start: datetime) -> tuple[str, str]:
    """Two suggested meeting slots on the next working days."""
    slots, day = [], start
    while len(slots) < 2:
        day += timedelta(days=1)
        if day.weekday() < 5:
            slots.append(day)
    return (f"{slots[0]:%A} {slots[0].day} {slots[0]:%b} at 10:00",
            f"{slots[1]:%A} {slots[1].day} {slots[1]:%b} at 14:00")


def suggest_reply(email: dict, your_name: str | None = None, now: datetime | None = None) -> str:
    """Draft reply text for one analysed email (a dict or a DataFrame row)."""
    your_name = your_name or config.your_name()
    now = now or datetime.now()
    action, category = email.get("action"), email.get("category")
    if action in ("Information only", "No action"):
        return ("No reply needed: SmartInbox classed this as "
                f"'{action}'. If you want to acknowledge it, a short 'Thanks, noted.' is enough.")

    hello = f"Hi {greeting_name(email.get('sender_name'), email.get('sender_email'))},"
    due = format_due(email.get("due_at"), now)
    if action == "Meeting/scheduling action":
        slot1, slot2 = next_working_slots(max(now, pd.Timestamp(email.get("received_at")).to_pydatetime()))
        line = MEETING_LINE.format(slot1=slot1, slot2=slot2)
    elif action == "Follow-up required":
        line = FOLLOW_UP_LINE.format(due=due)
    else:
        line = REPLY_LINES.get(category, REPLY_LINES["Work"]).format(due=due)
    subject = clean_subject(email.get("subject", ""))
    return f"{hello}\n\nRe: {subject}\n\n{line}\n\nBest regards,\n{your_name}"
