"""Shared test helpers: a temporary database, a trained model and fake Google services.

The fake services behave like the real Google API client (chained calls
ending in .execute()) and record every call, so tests can prove exactly what
SmartInbox would do in Gmail/Calendar - without any internet connection.
"""

import base64
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from smartinbox.classifier import train_default_model  # noqa: E402

TEST_ACCOUNT = "smartinbox.test@gmail.com"
WRITE_CALLS = {"messages.batchModify", "messages.import", "labels.create", "events.insert", "events.patch"}


@pytest.fixture(autouse=True)
def temp_database(tmp_path, monkeypatch):
    """Every test gets its own empty database and a known test account."""
    monkeypatch.setenv("SMARTINBOX_DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("SMARTINBOX_TEST_ACCOUNT", TEST_ACCOUNT)
    monkeypatch.delenv("SMARTINBOX_DEMO_MODE", raising=False)
    return tmp_path / "test.db"


@pytest.fixture(scope="session")
def model():
    """The real model, trained once on the synthetic training split."""
    return train_default_model()


# ---------------------------------------------------------------------------
# Fake Gmail
# ---------------------------------------------------------------------------
class _Call:
    def __init__(self, fn):
        self._fn = fn

    def execute(self):
        return self._fn()


def b64(text: str) -> str:
    return base64.urlsafe_b64encode(text.encode()).decode().rstrip("=")


def gmail_message(msg_id, subject, body, sender='"Tom Becker" <tom.becker@meridian.example>',
                  thread_id=None, internal_ms=1_764_840_000_000, labels=("INBOX", "UNREAD"), html=False):
    """A message shaped like the Gmail API's format='full' response."""
    part = {"mimeType": "text/html" if html else "text/plain", "body": {"data": b64(body)}}
    return {
        "id": msg_id, "threadId": thread_id or f"t-{msg_id}", "internalDate": str(internal_ms),
        "labelIds": list(labels), "snippet": body[:50],
        "payload": {"mimeType": "multipart/alternative",
                    "headers": [{"name": "From", "value": sender}, {"name": "Subject", "value": subject}],
                    "parts": [part]},
    }


class FakeGmail:
    def __init__(self, messages=(), labels=None, threads=None, account=TEST_ACCOUNT, page_size=2):
        self.messages_by_id = {m["id"]: m for m in messages}
        self.labels_by_name = dict(labels or {})
        self.threads_by_id = threads or {}
        self.account = account
        self.page_size = page_size
        self.calls = []  # list of (name, kwargs)
        self._next_label = 100

    @property
    def write_calls(self):
        return [c for c in self.calls if c[0] in WRITE_CALLS]

    # users() -> self, so service.users().messages() works
    def users(self):
        return self

    def getProfile(self, userId):
        self.calls.append(("getProfile", {}))
        return _Call(lambda: {"emailAddress": self.account})

    def messages(self):
        return _Messages(self)

    def labels(self):
        return _Labels(self)

    def threads(self):
        return _Threads(self)


class _Messages:
    def __init__(self, g):
        self.g = g

    def list(self, userId, q=None, maxResults=100, pageToken=None, labelIds=None):
        self.g.calls.append(("messages.list", {"q": q, "maxResults": maxResults, "pageToken": pageToken}))
        ids = sorted(self.g.messages_by_id)
        start = int(pageToken or 0)
        size = min(maxResults, self.g.page_size)
        page = ids[start:start + size]
        resp = {"messages": [{"id": i, "threadId": self.g.messages_by_id[i]["threadId"]} for i in page],
                "resultSizeEstimate": len(ids)}
        if start + size < len(ids):
            resp["nextPageToken"] = str(start + size)
        return _Call(lambda: resp)

    def get(self, userId, id, format="full"):
        self.g.calls.append(("messages.get", {"id": id}))
        return _Call(lambda: self.g.messages_by_id[id])

    def batchModify(self, userId, body):
        self.g.calls.append(("messages.batchModify", body))
        return _Call(lambda: {})

    def import_(self, userId, body, **kwargs):
        self.g.calls.append(("messages.import", {"body": body, **kwargs}))
        return _Call(lambda: {"id": f"imp{len(self.g.calls)}"})


class _Labels:
    def __init__(self, g):
        self.g = g

    def list(self, userId):
        self.g.calls.append(("labels.list", {}))
        return _Call(lambda: {"labels": [{"name": n, "id": i} for n, i in self.g.labels_by_name.items()]})

    def create(self, userId, body):
        self.g.calls.append(("labels.create", body))
        self.g._next_label += 1
        new_id = f"Label_{self.g._next_label}"
        self.g.labels_by_name[body["name"]] = new_id
        return _Call(lambda: {"id": new_id, "name": body["name"]})


class _Threads:
    def __init__(self, g):
        self.g = g

    def get(self, userId, id, format="metadata", metadataHeaders=None):
        self.g.calls.append(("threads.get", {"id": id}))
        return _Call(lambda: self.g.threads_by_id.get(id, {"messages": []}))


# ---------------------------------------------------------------------------
# Fake Google Calendar
# ---------------------------------------------------------------------------
class FakeCalendar:
    def __init__(self, missing_event_ids=()):
        self.calls = []
        self.missing = set(missing_event_ids)

    def events(self):
        return self

    def insert(self, calendarId, body, sendUpdates=None):
        self.calls.append(("events.insert", {"calendarId": calendarId, "body": body, "sendUpdates": sendUpdates}))
        return _Call(lambda: {"id": f"evt{len(self.calls)}"})

    def patch(self, calendarId, eventId, body, sendUpdates=None):
        self.calls.append(("events.patch", {"eventId": eventId, "body": body, "sendUpdates": sendUpdates}))
        if eventId in self.missing:
            import httplib2
            from googleapiclient.errors import HttpError

            def fail():
                raise HttpError(httplib2.Response({"status": 404}), b"not found")
            return _Call(fail)
        return _Call(lambda: {"id": eventId})
