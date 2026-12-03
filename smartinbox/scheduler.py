"""Reply-by deadlines and Timeline buckets.

For every email that needs a response (reply, follow-up or meeting action):
  1. Look for an explicit deadline in the text ("by end of day", "within
     24 hours", "by Friday", "by 12 December"...). If found, use it.
  2. Otherwise use the default response time for its priority
     (config.SLA_HOURS, e.g. High = 4 hours).

Known limits (simple patterns, not full language understanding):
  * Only English phrases listed below are recognised.
  * A date without a month name ("by the 9th") is not recognised.
  * Meeting times ("on Thursday at 10:00") are not treated as reply deadlines.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta

from smartinbox import config

_F = re.IGNORECASE
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august",
          "september", "october", "november", "december"]

WITHIN_HOURS = re.compile(r"\bwithin (\d{1,2}) hours?\b", _F)
TIME_OF_DAY = re.compile(r"\b(?:by|before) (\d{1,2})(?::(\d{2}))?\s?(am|pm)\b", _F)
TODAY = re.compile(r"\b(today|end of (the )?day|eod|cob|close of business)\b", _F)
TONIGHT = re.compile(r"\btonight\b", _F)
TOMORROW = re.compile(r"\b(by )?tomorrow( morning)?\b", _F)
BY_WEEKDAY = re.compile(r"\b(?:by|before) (" + "|".join(WEEKDAYS) + r")\b", _F)
BY_DATE = re.compile(r"\b(?:by|before) (\d{1,2}) (" + "|".join(m[:3] for m in MONTHS) + r")[a-z]*\b", _F)
END_OF_WEEK = re.compile(r"\bend of (the |this )?week\b", _F)


def _at(day: datetime, hour: int, minute: int = 0) -> datetime:
    return day.replace(hour=hour, minute=minute, second=0, microsecond=0)


def find_explicit_deadline(text: str, received: datetime) -> tuple[datetime | None, str]:
    """Return (deadline, matched phrase) or (None, '') if the text names no deadline."""
    text = text or ""
    eod = config.END_OF_DAY_HOUR

    m = WITHIN_HOURS.search(text)
    if m:
        return received + timedelta(hours=int(m.group(1))), m.group(0)

    if TODAY.search(text) or TONIGHT.search(text):
        t = TIME_OF_DAY.search(text)
        if t:  # "before 3pm today"
            hour = int(t.group(1)) % 12 + (12 if t.group(3).lower() == "pm" else 0)
            due = _at(received, hour, int(t.group(2) or 0))
            phrase = t.group(0) + " today"
        elif TONIGHT.search(text):
            due, phrase = _at(received, 21), "tonight"
        else:
            due, phrase = _at(received, eod), TODAY.search(text).group(0)
        if due <= received:  # e.g. "end of day" sent at 18:00
            due = received + timedelta(hours=2)
        return due, phrase

    m = TOMORROW.search(text)
    if m:
        next_day = received + timedelta(days=1)
        hour = 10 if m.group(2) else eod
        return _at(next_day, hour), m.group(0).strip()

    m = BY_WEEKDAY.search(text)
    if m:
        target = WEEKDAYS.index(m.group(1).lower())
        days_ahead = (target - received.weekday()) % 7 or 7
        return _at(received + timedelta(days=days_ahead), eod), m.group(0)

    m = BY_DATE.search(text)
    if m:
        month = [x[:3] for x in MONTHS].index(m.group(2).lower()[:3]) + 1
        day = int(m.group(1))
        try:
            due = datetime(received.year, month, day, eod)
            if due < received:
                due = datetime(received.year + 1, month, day, eod)
            return due, m.group(0)
        except ValueError:  # e.g. "by 31 February"
            pass

    if END_OF_WEEK.search(text):
        days_ahead = (4 - received.weekday()) % 7  # Friday
        due = _at(received + timedelta(days=days_ahead), eod)
        if due > received:
            return due, "end of the week"

    return None, ""


def compute_due(received: datetime, priority: str, action: str, text: str) -> tuple[datetime | None, str]:
    """Reply-by deadline for one email, with a short explanation."""
    if action not in config.ACTIONS_NEEDING_RESPONSE:
        return None, "no response needed"
    due, phrase = find_explicit_deadline(text, received)
    if due is not None:
        return due, f"deadline in email: '{phrase}'"
    hours = config.SLA_HOURS[priority]
    return received + timedelta(hours=hours), f"default for {priority} priority ({hours}h)"


BUCKETS = ["Overdue", "Due today", "Upcoming", "Done", "No deadline"]


def bucket(due: datetime | None, status: str, now: datetime) -> str:
    """Which Timeline group an email belongs to right now."""
    if status == "Done":
        return "Done"
    if due is None:
        return "No deadline"
    if due < now:
        return "Overdue"
    if due.date() == now.date():
        return "Due today"
    return "Upcoming"
