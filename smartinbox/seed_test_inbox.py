"""Load synthetic emails into the Gmail TEST account (load_test_emails.bat).

Why: it lets you watch SmartInbox work inside a real Gmail inbox without
using any real email. The emails come from the synthetic TEST split
(templates the model never trained on), re-dated to the last few days.

How: Gmail's "import" call places each message straight into the inbox as
if it had been received. Nothing is sent to anyone, and the fictional
sender addresses (*.example) do not exist. Every imported email also gets
the label "SmartInbox Test Data", so you can find or delete them all later.

Safety: refuses to run unless you are signed in as SMARTINBOX_TEST_ACCOUNT,
and asks you to type the address again before importing.
"""

from __future__ import annotations

import argparse
import base64
import sys
from datetime import datetime, timedelta
from email.message import EmailMessage
from email.utils import format_datetime, make_msgid

import pandas as pd

from smartinbox import config
from smartinbox.data_generator import TRUTH_COLUMNS

SEED_LABEL = "SmartInbox Test Data"


def select_seed_emails(count: int, now: datetime, days: int = 3) -> pd.DataFrame:
    """Pick `count` test-split emails and spread them over the last `days` days."""
    df = pd.read_csv(config.SYNTHETIC_CSV)
    df = df[df["split"] == "test"].sample(n=min(count, (df["split"] == "test").sum()),
                                          random_state=config.RANDOM_SEED)
    df = df.drop(columns=[c for c in TRUTH_COLUMNS if c in df.columns])
    ages = (config.SYNTHETIC_NOW - pd.to_datetime(df["received_at"])).dt.total_seconds()
    scaled = ages / ages.max() * days * 86400 if ages.max() > 0 else ages
    df["received_at"] = [now - timedelta(seconds=float(s) + 300) for s in scaled]
    return df.sort_values("received_at").reset_index(drop=True)


def build_raw_message(row: dict, to_address: str) -> str:
    """An RFC 822 email, base64url-encoded as Gmail's API expects."""
    msg = EmailMessage()
    msg["From"] = f'"{row["sender_name"]}" <{row["sender_email"]}>'
    msg["To"] = to_address
    msg["Subject"] = row["subject"]
    msg["Date"] = format_datetime(pd.Timestamp(row["received_at"]).to_pydatetime().astimezone())
    msg["Message-ID"] = make_msgid(domain="smartinbox.example")
    msg["X-SmartInbox-Synthetic"] = "true"
    msg.set_content(row["body"])
    return base64.urlsafe_b64encode(msg.as_bytes()).decode()


def import_emails(gmail_service, emails: pd.DataFrame, to_address: str, label_id: str) -> int:
    """Import each email into the inbox (unread). Returns how many were imported."""
    done = 0
    for row in emails.to_dict("records"):
        gmail_service.users().messages().import_(
            userId="me",
            body={"raw": build_raw_message(row, to_address), "labelIds": ["INBOX", "UNREAD", label_id]},
            internalDateSource="dateHeader", neverMarkSpam=True, processForCalendar=False,
        ).execute()
        done += 1
    return done


def main(argv: list[str] | None = None) -> int:
    from smartinbox.gmail_auth import GoogleSetupError, account_matches, build_services, load_credentials
    from smartinbox.gmail_client import GmailClient

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--count", type=int, default=40, help="how many emails to import (max 175)")
    parser.add_argument("--yes", action="store_true", help="skip the typed confirmation")
    args = parser.parse_args(argv)

    try:
        creds = load_credentials()
    except GoogleSetupError as exc:
        print("ERROR: " + str(exc))
        return 1
    if creds is None:
        print("ERROR: not connected yet. Run connect_gmail.bat first.")
        return 1
    gmail, _ = build_services(creds)
    client = GmailClient(gmail)
    account = client.account_email()
    ok, message = account_matches(account, config.get_test_account())
    if not ok:
        print("STOPPED: " + message)
        return 1

    existing = client.label_map()
    if SEED_LABEL in existing:
        already = gmail.users().messages().list(userId="me", labelIds=[existing[SEED_LABEL]],
                                                maxResults=1).execute().get("resultSizeEstimate", 0)
        if already:
            print(f"Note: this inbox already contains SmartInbox test emails (label '{SEED_LABEL}').")

    emails = select_seed_emails(args.count, datetime.now())
    print(f"About to import {len(emails)} synthetic emails into {account}.")
    if not args.yes:
        typed = input("Type the test account address to confirm: ").strip().lower()
        if typed != account:
            print("Address did not match. Nothing was imported.")
            return 1
    label_id = client.ensure_labels([SEED_LABEL])[SEED_LABEL]
    count = import_emails(gmail, emails, account, label_id)
    print(f"Done: imported {count} emails. Open the app's 'Gmail & Calendar' page and click 'Fetch & analyse'.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
