"""The full SmartInbox pipeline for a batch of emails.

    emails  ->  category + action (classifier.py)
            ->  priority (priority.py)
            ->  reply-by deadline (scheduler.py)

The input DataFrame needs: email_id, sender_name, sender_email, subject,
body and received_at. The same function is used for synthetic emails and
for emails fetched from Gmail.
"""

from __future__ import annotations

import pandas as pd

from smartinbox import config
from smartinbox.classifier import SmartInboxModel
from smartinbox.priority import score_priority
from smartinbox.scheduler import compute_due

REQUIRED_COLUMNS = ["email_id", "sender_name", "sender_email", "subject", "body", "received_at"]


def analyse(emails: pd.DataFrame, model: SmartInboxModel, vips: set[str] | None = None,
            use_rules: bool = True, use_ml: bool = True) -> pd.DataFrame:
    """Return a copy of `emails` with all prediction columns added."""
    missing = [c for c in REQUIRED_COLUMNS if c not in emails.columns]
    if missing:
        raise ValueError(f"Email data is missing columns: {missing}")
    df = emails.copy()
    df["subject"] = df["subject"].fillna("").astype(str)
    df["body"] = df["body"].fillna("").astype(str)
    df["sender_email"] = df["sender_email"].fillna("").astype(str)
    df["received_at"] = pd.to_datetime(df["received_at"])
    if df.empty:
        return df

    preds = model.predict(df, use_rules=use_rules, use_ml=use_ml)
    df = df.join(preds)
    vips = vips if vips is not None else config.vip_senders()

    priorities, scores, p_reasons, dues, due_reasons = [], [], [], [], []
    for row in df.itertuples():
        label, score, reasons = score_priority(row.subject, row.body, row.sender_email,
                                               row.category, row.action, vips)
        due, due_reason = compute_due(row.received_at.to_pydatetime(), label, row.action,
                                      f"{row.subject}\n{row.body}")
        priorities.append(label)
        scores.append(score)
        p_reasons.append("; ".join(reasons) if reasons else "no priority signals")
        dues.append(due)
        due_reasons.append(due_reason)
    df["priority"] = priorities
    df["priority_score"] = scores
    df["priority_reason"] = p_reasons
    df["due_at"] = pd.to_datetime(pd.Series(dues, index=df.index, dtype="object"))
    df["due_reason"] = due_reasons
    return df
