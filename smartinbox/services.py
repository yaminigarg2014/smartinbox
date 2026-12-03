"""Glue between the pages and the logic modules (no Streamlit code here).

Keeping this separate means the same steps can be tested without a browser.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime

import pandas as pd

from smartinbox import config, database
from smartinbox.classifier import SmartInboxModel
from smartinbox.email_source import CsvEmailSource, GmailEmailSource
from smartinbox.pipeline import analyse
from smartinbox.scheduler import bucket

SOURCES = {"synthetic": "Synthetic demo inbox", "gmail": "Gmail test account"}


def now_for(source: str, synthetic_now: datetime | None = None) -> datetime:
    """'Now' for the Timeline: the simulated date for synthetic data, the real clock for Gmail."""
    if source == "synthetic":
        return synthetic_now or config.SYNTHETIC_NOW
    return datetime.now()


def load_synthetic(conn: sqlite3.Connection, model: SmartInboxModel, force: bool = False) -> int:
    """Analyse the synthetic inbox and store it (only if not stored yet, unless force)."""
    if force:
        database.delete_source(conn, "synthetic")
    if database.count_emails(conn, "synthetic") and not force:
        return 0
    emails = CsvEmailSource().fetch()
    return database.save_analysed(conn, analyse(emails, model), "synthetic")


def fetch_gmail(conn: sqlite3.Connection, model: SmartInboxModel, client, query: str,
                max_results: int) -> int:
    """Read emails from the Gmail test account, analyse them and store them locally."""
    emails = GmailEmailSource(client, query, max_results).fetch()
    if emails.empty:
        return 0
    return database.save_analysed(conn, analyse(emails, model), "gmail")


def with_buckets(inbox: pd.DataFrame, now: datetime) -> pd.DataFrame:
    """Add the Timeline bucket (Overdue / Due today / Upcoming / Done / No deadline)."""
    df = inbox.copy()
    df["bucket"] = [bucket(None if pd.isna(d) else d.to_pydatetime(), s, now)
                    for d, s in zip(df["due_at"], df["status"])]
    return df


def analyse_one(model: SmartInboxModel, sender_name: str, sender_email: str, subject: str,
                body: str, received_at: datetime | None = None) -> dict:
    """Classify a single email typed into the Model Demo page."""
    df = pd.DataFrame([{"email_id": "DEMO", "sender_name": sender_name, "sender_email": sender_email,
                        "subject": subject, "body": body,
                        "received_at": received_at or config.SYNTHETIC_NOW}])
    return analyse(df, model).iloc[0].to_dict()


@dataclass
class GoogleStatus:
    running_in_cloud: bool
    has_credentials_file: bool
    has_token: bool
    test_account: str

    @property
    def ready(self) -> bool:
        return (not self.running_in_cloud and self.has_credentials_file and self.has_token
                and bool(self.test_account))


def google_status() -> GoogleStatus:
    """What is set up for Gmail on this computer (nothing is contacted)."""
    import os

    cloud = os.environ.get("SMARTINBOX_DEMO_MODE", "").lower() in ("1", "true", "yes")
    return GoogleStatus(cloud, config.CREDENTIALS_FILE.exists(), config.TOKEN_FILE.exists(),
                        config.get_test_account())


def connect_google():
    """Return (GmailClient, calendar service, account email, guard ok, guard message, missing scopes)."""
    from smartinbox.gmail_auth import account_matches, build_services, load_credentials, missing_scopes
    from smartinbox.gmail_client import GmailClient

    creds = load_credentials()
    if creds is None:
        raise RuntimeError("Not connected. Double-click connect_gmail.bat first.")
    gmail, calendar = build_services(creds)
    client = GmailClient(gmail)
    account = client.account_email()
    ok, message = account_matches(account, config.get_test_account())
    return client, calendar, account, ok, message, missing_scopes(creds)
