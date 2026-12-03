"""Reading emails and changing labels in the Gmail TEST account.

All Google calls go through the small GmailClient class, so the tests can
swap in a fake Gmail service and check exactly which calls would be made.
SmartInbox never sends, deletes, archives or marks emails as read.
"""

from __future__ import annotations

import base64
import html
import re
from datetime import datetime
from email.utils import parseaddr

import pandas as pd

MAX_BODY_CHARS = 5000
BATCH_LIMIT = 1000  # Gmail's maximum ids per batchModify call


def _decode(data: str) -> str:
    """Gmail sends message bodies as base64url text."""
    if not data:
        return ""
    padded = data + "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(padded.encode()).decode("utf-8", errors="replace")


def _html_to_text(raw_html: str) -> str:
    text = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw_html)
    text = re.sub(r"(?i)<br\s*/?>|</p>|</div>", "\n", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"[ \t]+", " ", re.sub(r"\n\s*\n+", "\n\n", text)).strip()


def _find_part(payload: dict, mime: str) -> str:
    """Depth-first search for the first body part of a given type."""
    if payload.get("mimeType") == mime and payload.get("body", {}).get("data"):
        return _decode(payload["body"]["data"])
    for part in payload.get("parts", []) or []:
        found = _find_part(part, mime)
        if found:
            return found
    return ""


def strip_quoted_reply(text: str) -> str:
    """Keep only the newest message: drop 'On ... wrote:' and '>' quoted lines."""
    lines = []
    for line in text.splitlines():
        if re.match(r"^\s*On .{5,200} wrote:\s*$", line) or line.startswith("-----Original Message"):
            break
        if not line.startswith(">"):
            lines.append(line)
    return "\n".join(lines).strip()


def parse_message(msg: dict) -> dict:
    """Turn one Gmail API message into the columns SmartInbox uses."""
    payload = msg.get("payload", {})
    headers = {h["name"].lower(): h["value"] for h in payload.get("headers", [])}
    name, address = parseaddr(headers.get("from", ""))
    body = _find_part(payload, "text/plain") or _html_to_text(_find_part(payload, "text/html"))
    body = strip_quoted_reply(body) or msg.get("snippet", "")
    return {
        "email_id": msg["id"],
        "thread_id": msg.get("threadId"),
        "sender_name": name or address,
        "sender_email": address.lower(),
        "subject": headers.get("subject", "(no subject)"),
        "body": body[:MAX_BODY_CHARS],
        "received_at": datetime.fromtimestamp(int(msg.get("internalDate", 0)) / 1000),
        "internal_date": int(msg.get("internalDate", 0)),
        "gmail_label_ids": ";".join(msg.get("labelIds", [])),
    }


class GmailClient:
    """Thin wrapper around the Gmail API service object."""

    def __init__(self, service):
        self.service = service

    # ---------------- reading ----------------
    def account_email(self) -> str:
        return self.service.users().getProfile(userId="me").execute()["emailAddress"].lower()

    def list_message_ids(self, query: str, max_results: int) -> list[dict]:
        """Message ids matching a Gmail search (same syntax as the Gmail search box)."""
        found, token = [], None
        while len(found) < max_results:
            resp = self.service.users().messages().list(
                userId="me", q=query, maxResults=min(500, max_results - len(found)),
                pageToken=token).execute()
            found.extend(resp.get("messages", []))
            token = resp.get("nextPageToken")
            if not token:
                break
        return found[:max_results]

    def replied_message_ids(self, emails: list[dict]) -> set[str]:
        """Ids of fetched emails that you have already answered.

        An email counts as replied when its conversation contains a message
        you SENT after it arrived.
        """
        replied: set[str] = set()
        by_thread: dict[str, list[dict]] = {}
        for e in emails:
            by_thread.setdefault(e["thread_id"], []).append(e)
        for thread_id, items in by_thread.items():
            thread = self.service.users().threads().get(
                userId="me", id=thread_id, format="metadata", metadataHeaders=["Date"]).execute()
            sent_times = [int(m.get("internalDate", 0)) for m in thread.get("messages", [])
                          if "SENT" in m.get("labelIds", [])]
            for e in items:
                if any(t > e["internal_date"] for t in sent_times):
                    replied.add(e["email_id"])
        return replied

    def fetch_emails(self, query: str, max_results: int) -> pd.DataFrame:
        """Fetch, parse and check reply status for emails matching `query`."""
        emails = []
        for ref in self.list_message_ids(query, max_results):
            msg = self.service.users().messages().get(userId="me", id=ref["id"], format="full").execute()
            if "SENT" in msg.get("labelIds", []) and "INBOX" not in msg.get("labelIds", []):
                continue  # your own sent mail is not something to triage
            emails.append(parse_message(msg))
        replied = self.replied_message_ids(emails)
        for e in emails:
            e["is_replied"] = int(e["email_id"] in replied)
        columns = ["email_id", "thread_id", "sender_name", "sender_email", "subject", "body",
                   "received_at", "internal_date", "gmail_label_ids", "is_replied"]
        return pd.DataFrame(emails, columns=columns)

    # ---------------- labels ----------------
    def label_map(self) -> dict[str, str]:
        """{label name: label id} for every label in the account."""
        resp = self.service.users().labels().list(userId="me").execute()
        return {lab["name"]: lab["id"] for lab in resp.get("labels", [])}

    def ensure_labels(self, names: list[str]) -> dict[str, str]:
        """Create any missing labels (and their parents, so Gmail nests them)."""
        existing = self.label_map()
        wanted: list[str] = []
        for name in names:
            parts = name.split("/")
            for i in range(1, len(parts) + 1):
                parent = "/".join(parts[:i])
                if parent not in wanted:
                    wanted.append(parent)
        for name in wanted:
            if name not in existing:
                created = self.service.users().labels().create(userId="me", body={
                    "name": name, "labelListVisibility": "labelShow",
                    "messageListVisibility": "show"}).execute()
                existing[name] = created["id"]
        return existing

    def batch_modify(self, message_ids: list[str], add_ids: list[str], remove_ids: list[str]) -> int:
        """Add/remove labels on many messages. Returns the number of API calls made."""
        calls = 0
        for start in range(0, len(message_ids), BATCH_LIMIT):
            chunk = message_ids[start:start + BATCH_LIMIT]
            self.service.users().messages().batchModify(userId="me", body={
                "ids": chunk, "addLabelIds": add_ids, "removeLabelIds": remove_ids}).execute()
            calls += 1
        return calls
