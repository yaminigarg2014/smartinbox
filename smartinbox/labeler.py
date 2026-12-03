"""Turn SmartInbox decisions into Gmail labels – preview first, then apply.

Labels created (all under one parent so they are easy to find or delete):
    SmartInbox/Category/<Work|Finance|...>
    SmartInbox/Priority/<High|Medium|Low>
    SmartInbox/Action/<Reply-required|...>
    SmartInbox/Due/<Overdue|Today|Upcoming>   (only for open emails with a deadline)
    SmartInbox/Needs-review

Applying is "idempotent": running it twice gives the same result. Old
SmartInbox labels that no longer fit are removed; any other label you have
is never touched. Emails are never archived, deleted or marked as read.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

import pandas as pd

from smartinbox import config
from smartinbox.scheduler import bucket

ROOT = config.LABEL_ROOT
DUE_NAMES = {"Overdue": "Overdue", "Due today": "Today", "Upcoming": "Upcoming"}


def _slug(text: str) -> str:
    """'Meeting/scheduling action' -> 'Meeting-scheduling-action' (a '/' would create a sub-label)."""
    return text.replace("/", "-").replace(" ", "-")


def desired_labels(row: dict, now: datetime) -> list[str]:
    """The full SmartInbox label names one email should carry right now."""
    labels = [
        f"{ROOT}/Category/{_slug(row['category'])}",
        f"{ROOT}/Priority/{row['priority']}",
        f"{ROOT}/Action/{_slug(row['action'])}",
    ]
    due = row.get("due_at")
    due = None if due is None or pd.isna(due) else pd.Timestamp(due).to_pydatetime()
    b = bucket(due, row.get("status", "Open"), now)
    if b in DUE_NAMES:
        labels.append(f"{ROOT}/Due/{DUE_NAMES[b]}")
    if row.get("needs_review") and not row.get("reviewed"):
        labels.append(f"{ROOT}/Needs-review")
    return labels


def split_label_ids(value) -> list[str]:
    """'INBOX;UNREAD;Label_5' -> ['INBOX', 'UNREAD', 'Label_5'] (empty/missing -> [])."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return []
    return [i for i in str(value).split(";") if i]


def is_smartinbox_label(name: str) -> bool:
    return name == ROOT or name.startswith(ROOT + "/")


@dataclass
class PlanItem:
    email_id: str
    subject: str
    add: list[str] = field(default_factory=list)
    remove: list[str] = field(default_factory=list)


def build_label_plan(inbox: pd.DataFrame, now: datetime, id_to_name: dict[str, str]) -> list[PlanItem]:
    """Work out label changes for each email WITHOUT changing anything.

    `id_to_name` maps Gmail label ids to names, so we can tell which
    SmartInbox labels an email already has.
    """
    plan = []
    for row in inbox.to_dict("records"):
        current = {id_to_name.get(i, "") for i in split_label_ids(row.get("gmail_label_ids"))}
        current_si = {n for n in current if is_smartinbox_label(n) and n != ROOT}
        desired = set(desired_labels(row, now))
        add, remove = sorted(desired - current), sorted(current_si - desired)
        if add or remove:
            plan.append(PlanItem(row["email_id"], row.get("subject", ""), add, remove))
    return plan


def plan_to_frame(plan: list[PlanItem]) -> pd.DataFrame:
    """Readable preview table for the app."""
    strip = lambda names: ", ".join(n.removeprefix(ROOT + "/") for n in names) or "-"
    return pd.DataFrame([{"Subject": p.subject, "Labels to add": strip(p.add),
                          "Labels to remove": strip(p.remove)} for p in plan])


def apply_label_plan(client, plan: list[PlanItem], current_ids: dict[str, list[str]],
                     dry_run: bool = True) -> dict:
    """Apply the plan in Gmail (unless dry_run). Returns a summary.

    Emails needing the same changes are grouped into one batchModify call.
    `current_ids` is {email_id: [label ids it has now]}; the summary returns
    the new list for each email so the local database stays in step.
    """
    summary = {"emails": len(plan), "api_calls": 0, "dry_run": dry_run, "new_label_ids": {}}
    if not plan:
        return summary
    all_names = sorted({n for p in plan for n in p.add + p.remove})
    if dry_run:
        return summary
    name_to_id = client.ensure_labels(all_names)
    groups: dict[tuple, list[str]] = {}
    for p in plan:
        key = (tuple(name_to_id[n] for n in p.add), tuple(name_to_id[n] for n in p.remove if n in name_to_id))
        groups.setdefault(key, []).append(p.email_id)
    for (add_ids, remove_ids), ids in groups.items():
        summary["api_calls"] += client.batch_modify(ids, list(add_ids), list(remove_ids))
        for eid in ids:
            now_ids = [i for i in current_ids.get(eid, []) if i not in remove_ids]
            summary["new_label_ids"][eid] = now_ids + [i for i in add_ids if i not in now_ids]
    return summary
