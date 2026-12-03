"""Where emails come from.

Both sources return the same columns, so the rest of the app does not care
whether an email is synthetic or came from your Gmail test account:
    email_id, thread_id, sender_name, sender_email, subject, body,
    received_at, is_replied (+ split for synthetic, gmail_label_ids for Gmail)
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from smartinbox import config
from smartinbox.data_generator import TRUTH_COLUMNS


class CsvEmailSource:
    """Synthetic emails from data/synthetic_emails.csv (answers removed)."""

    def __init__(self, path: Path = config.SYNTHETIC_CSV):
        self.path = path

    def fetch(self) -> pd.DataFrame:
        df = pd.read_csv(self.path)
        df = df.drop(columns=[c for c in TRUTH_COLUMNS if c in df.columns])
        df["thread_id"] = None
        return df


class GmailEmailSource:
    """Emails from the Gmail TEST account (see gmail_client.py)."""

    def __init__(self, client, query: str = config.DEFAULT_GMAIL_QUERY,
                 max_results: int = config.DEFAULT_GMAIL_MAX_RESULTS):
        self.client, self.query, self.max_results = client, query, max_results

    def fetch(self) -> pd.DataFrame:
        return self.client.fetch_emails(self.query, self.max_results)
