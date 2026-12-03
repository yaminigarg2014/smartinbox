"""Reply-by deadlines as Google Calendar events (TEST account, primary calendar).

Each open email with a deadline can get one event:
    "[SmartInbox] Reply: <subject>"  – 30 minutes at the deadline, with a
    pop-up reminder 30 minutes before. Overdue items are placed at the next
    half hour so they are still visible.

Safety
  * No attendees are ever added and sendUpdates="none", so nobody is invited
    or emailed.
  * Events are marked "free" so they do not block your availability.
  * The event id is saved, so running it again UPDATES the same event
    instead of creating duplicates. Only events SmartInbox created are touched.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

import pandas as pd

from smartinbox import config
from smartinbox.text_utils import clean_subject

PRIORITY_COLOUR = {"High": "11", "Medium": "5", "Low": "2"}  # Google colour ids: red, yellow, green


def _round_up_half_hour(dt: datetime) -> datetime:
    dt = dt.replace(second=0, microsecond=0)
    extra = (30 - dt.minute % 30) % 30 or 30
    return dt + timedelta(minutes=extra)


def gmail_link(email_id: str, account: str) -> str:
    return f"https://mail.google.com/mail/?authuser={account}#all/{email_id}"


@dataclass
class EventPlanItem:
    email_id: str
    subject: str
    priority: str
    start: datetime
    overdue: bool
    mode: str  # "create" or "update"
    event_id: str | None


def plan_events(inbox: pd.DataFrame, now: datetime, priorities=("High", "Medium"),
                limit: int = config.MAX_CALENDAR_EVENTS_PER_RUN) -> list[EventPlanItem]:
    """Which events would be created or updated (no changes are made)."""
    rows = inbox[(inbox["status"] != "Done") & inbox["due_at"].notna()
                 & inbox["priority"].isin(priorities)].sort_values("due_at")
    plan = []
    for row in rows.head(limit).to_dict("records"):
        due = pd.Timestamp(row["due_at"]).to_pydatetime()
        overdue = due < now
        start = _round_up_half_hour(now) if overdue else due
        event_id = row.get("calendar_event_id")
        # pandas stores "no value" as NaN, which Python would otherwise treat as a real id
        event_id = None if event_id is None or pd.isna(event_id) or event_id == "" else str(event_id)
        plan.append(EventPlanItem(row["email_id"], clean_subject(row["subject"]), row["priority"],
                                  start, overdue, "update" if event_id else "create", event_id))
    return plan


def plan_to_frame(plan: list[EventPlanItem]) -> pd.DataFrame:
    return pd.DataFrame([{"Event": ("OVERDUE - " if p.overdue else "") + f"Reply: {p.subject}",
                          "Priority": p.priority, "Starts": p.start.strftime("%a %d %b %H:%M"),
                          "Will": p.mode} for p in plan])


def build_event(item: EventPlanItem, row: dict, account: str) -> dict:
    """The Calendar API body for one event."""
    start = item.start.astimezone()  # attach your computer's time zone
    end = start + timedelta(minutes=config.CALENDAR_EVENT_MINUTES)
    title = f"{config.CALENDAR_EVENT_PREFIX} {'OVERDUE - ' if item.overdue else ''}Reply: {item.subject}"
    description = "\n".join([
        f"From: {row.get('sender_name')} <{row.get('sender_email')}>",
        f"Category: {row.get('category')} | Priority: {row.get('priority')} | Action: {row.get('action')}",
        f"Deadline: {row.get('due_reason')}",
        f"Open in Gmail: {gmail_link(item.email_id, account)}",
        "",
        "Created by SmartInbox. No one else was invited.",
    ])
    return {
        "summary": title,
        "description": description,
        "start": {"dateTime": start.isoformat()},
        "end": {"dateTime": end.isoformat()},
        "status": "confirmed",  # brings back an event you had deleted, instead of leaving it hidden
        "transparency": "transparent",
        "colorId": PRIORITY_COLOUR.get(item.priority, "2"),
        "reminders": {"useDefault": False,
                      "overrides": [{"method": "popup", "minutes": config.CALENDAR_REMINDER_MINUTES}]},
        "extendedProperties": {"private": {"smartinbox_email_id": item.email_id}},
    }


def apply_event_plan(calendar_service, plan: list[EventPlanItem], inbox: pd.DataFrame, account: str,
                     dry_run: bool = True) -> dict[str, str]:
    """Create/update the events (unless dry_run). Returns {email_id: event_id}."""
    if dry_run:
        return {}
    from googleapiclient.errors import HttpError

    rows = inbox.set_index("email_id").to_dict("index")
    events = calendar_service.events()
    result = {}
    for item in plan:
        body = build_event(item, {"email_id": item.email_id, **rows[item.email_id]}, account)
        created = None
        if item.mode == "update" and item.event_id:
            try:
                created = events.patch(calendarId="primary", eventId=item.event_id, body=body,
                                       sendUpdates="none").execute()
            except HttpError as exc:
                if exc.resp.status not in (404, 410):  # 404/410: you deleted it, so make a new one
                    raise
        if created is None:
            created = events.insert(calendarId="primary", body=body, sendUpdates="none").execute()
        result[item.email_id] = created["id"]
    return result
