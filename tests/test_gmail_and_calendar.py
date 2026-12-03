"""Gmail and Calendar logic against FAKE Google services (no internet, no real account).

These tests prove the safety rules: preview mode makes no write calls, the
account guard blocks other accounts, labels are idempotent, events never
invite anyone. They cannot prove that the real Google API behaves exactly
like the fake - that is what the live checklist (docs/LIVE_TEST_CHECKLIST.md) is for.
"""

import base64
from datetime import datetime
from email import message_from_bytes

import pandas as pd
import pytest

from conftest import TEST_ACCOUNT, FakeCalendar, FakeGmail, gmail_message
from smartinbox import calendar_client, labeler, seed_test_inbox, services
from smartinbox.gmail_auth import account_matches
from smartinbox.gmail_client import GmailClient, parse_message, strip_quoted_reply

NOW = datetime(2026, 12, 4, 10, 0)


# ---------------- account guard ----------------
def test_account_guard():
    assert account_matches(TEST_ACCOUNT, TEST_ACCOUNT)[0]
    assert account_matches(TEST_ACCOUNT.upper(), TEST_ACCOUNT)[0]
    ok, msg = account_matches("my.personal@gmail.com", TEST_ACCOUNT)
    assert not ok and "will not use" in msg
    assert not account_matches(TEST_ACCOUNT, "")[0]


# ---------------- reading ----------------
def test_parse_plain_and_html_messages():
    plain = parse_message(gmail_message("m1", "Hello", "Can you call me?\n\nOn Mon, Tom wrote:\n> old text"))
    assert plain["sender_email"] == "tom.becker@meridian.example" and plain["sender_name"] == "Tom Becker"
    assert plain["body"] == "Can you call me?"
    assert plain["gmail_label_ids"] == "INBOX;UNREAD"
    html = parse_message(gmail_message("m2", "Hi", "<p>Hello &amp; welcome</p><script>x()</script>", html=True))
    assert html["body"] == "Hello & welcome"


def test_strip_quoted_reply():
    assert strip_quoted_reply("New\n> old\nmore") == "New\nmore"


def test_fetch_paginates_and_detects_replies():
    msgs = [gmail_message(f"m{i}", f"Subject {i}", "Can you check?", internal_ms=1_000 + i) for i in range(5)]
    threads = {"t-m1": {"messages": [{"labelIds": ["INBOX"], "internalDate": "1001"},
                                     {"labelIds": ["SENT"], "internalDate": "9999"}]},
               "t-m2": {"messages": [{"labelIds": ["SENT"], "internalDate": "1"},  # sent BEFORE: not a reply
                                     {"labelIds": ["INBOX"], "internalDate": "1002"}]}}
    fake = FakeGmail(msgs, threads=threads, page_size=2)
    df = GmailClient(fake).fetch_emails("in:inbox", max_results=5)
    assert len(df) == 5
    assert [c for c in fake.calls if c[0] == "messages.list"][0][1]["q"] == "in:inbox"
    assert sum(1 for c in fake.calls if c[0] == "messages.list") == 3  # 2 + 2 + 1
    assert df.set_index("email_id").is_replied.to_dict() == {"m0": 0, "m1": 1, "m2": 0, "m3": 0, "m4": 0}
    assert fake.write_calls == []  # reading never writes


def test_fetch_respects_max_results():
    fake = FakeGmail([gmail_message(f"m{i}", "s", "b") for i in range(6)], page_size=10)
    assert len(GmailClient(fake).fetch_emails("x", max_results=3)) == 3


def test_fetch_gmail_into_database(model):
    from smartinbox import database
    conn = database.connect()
    fake = FakeGmail([gmail_message("m1", "Invoice INV-55555 overdue", "Invoice INV-55555 is 30 days overdue.")])
    n = services.fetch_gmail(conn, model, GmailClient(fake), "in:inbox", 10)
    row = database.load_inbox(conn, "gmail").iloc[0]
    assert n == 1 and row.category == "Finance" and row.priority == "High"


# ---------------- labels ----------------
def _inbox(**overrides):
    row = {"email_id": "m1", "subject": "Board pack", "category": "Work", "priority": "High",
           "action": "Meeting/scheduling action", "due_at": pd.Timestamp("2026-12-04 15:00"),
           "status": "Open", "needs_review": True, "reviewed": 0, "gmail_label_ids": "INBOX"}
    row.update(overrides)
    return pd.DataFrame([row])


def test_desired_labels():
    names = labeler.desired_labels(_inbox().iloc[0].to_dict(), NOW)
    assert names == ["SmartInbox/Category/Work", "SmartInbox/Priority/High",
                     "SmartInbox/Action/Meeting-scheduling-action", "SmartInbox/Due/Today",
                     "SmartInbox/Needs-review"]
    done = labeler.desired_labels(_inbox(status="Done", reviewed=1).iloc[0].to_dict(), NOW)
    assert not [n for n in done if "/Due/" in n or "Needs-review" in n]


def test_label_preview_makes_no_changes():
    fake = FakeGmail()
    plan = labeler.build_label_plan(_inbox(), NOW, {"INBOX": "INBOX"})
    assert len(plan) == 1 and len(plan[0].add) == 5 and plan[0].remove == []
    summary = labeler.apply_label_plan(GmailClient(fake), plan, {"m1": ["INBOX"]}, dry_run=True)
    assert summary["dry_run"] and fake.calls == []


def test_apply_labels_creates_nested_labels_and_is_idempotent():
    fake = FakeGmail(labels={"INBOX": "INBOX"})
    client = GmailClient(fake)
    inbox = _inbox()
    plan = labeler.build_label_plan(inbox, NOW, {"INBOX": "INBOX"})
    summary = labeler.apply_label_plan(client, plan, {"m1": ["INBOX"]}, dry_run=False)
    created = [c[1]["name"] for c in fake.calls if c[0] == "labels.create"]
    assert created.index("SmartInbox") < created.index("SmartInbox/Category") < created.index("SmartInbox/Category/Work")
    modify = [c[1] for c in fake.calls if c[0] == "messages.batchModify"]
    assert len(modify) == 1 and modify[0]["ids"] == ["m1"] and len(modify[0]["addLabelIds"]) == 5
    # second run with the updated label ids: nothing left to do
    inbox2 = inbox.assign(gmail_label_ids=";".join(summary["new_label_ids"]["m1"]))
    id_to_name = {v: k for k, v in fake.labels_by_name.items()}
    assert labeler.build_label_plan(inbox2, NOW, id_to_name) == []


def test_old_smartinbox_labels_are_swapped_but_other_labels_kept():
    labels = {"INBOX": "INBOX", "SmartInbox/Due/Upcoming": "L1", "SmartInbox/Priority/High": "L2",
              "My own label": "L9"}
    id_to_name = {v: k for k, v in labels.items()}
    inbox = _inbox(gmail_label_ids="INBOX;L1;L2;L9", needs_review=False, due_at=pd.Timestamp("2026-12-03 09:00"))
    plan = labeler.build_label_plan(inbox, NOW, id_to_name)
    assert plan[0].remove == ["SmartInbox/Due/Upcoming"]
    assert "SmartInbox/Due/Overdue" in plan[0].add and "SmartInbox/Priority/High" not in plan[0].add


def test_split_label_ids_handles_missing_values():
    assert labeler.split_label_ids("INBOX;L1") == ["INBOX", "L1"]
    assert labeler.split_label_ids(None) == [] and labeler.split_label_ids(float("nan")) == []
    assert labeler.split_label_ids("") == []


def test_batch_modify_splits_large_batches():
    fake = FakeGmail()
    calls = GmailClient(fake).batch_modify([f"m{i}" for i in range(2500)], ["L1"], [])
    assert calls == 3 and [len(c[1]["ids"]) for c in fake.calls] == [1000, 1000, 500]


# ---------------- calendar ----------------
def _cal_inbox():
    return pd.DataFrame([
        {"email_id": "a", "subject": "Re: Budget", "priority": "High", "status": "Open",
         "due_at": pd.Timestamp("2026-12-04 15:00"), "calendar_event_id": None, "sender_name": "Priya",
         "sender_email": "p@x.example", "category": "Work", "action": "Reply required", "due_reason": "r"},
        {"email_id": "b", "subject": "Overdue thing", "priority": "Medium", "status": "Open",
         "due_at": pd.Timestamp("2026-12-03 09:00"), "calendar_event_id": "evt-old", "sender_name": "Tom",
         "sender_email": "t@x.example", "category": "Work", "action": "Follow-up required", "due_reason": "r"},
        {"email_id": "c", "subject": "Done already", "priority": "High", "status": "Done",
         "due_at": pd.Timestamp("2026-12-04 12:00"), "calendar_event_id": None, "sender_name": "X",
         "sender_email": "x@x.example", "category": "Work", "action": "Reply required", "due_reason": "r"},
        {"email_id": "d", "subject": "Low one", "priority": "Low", "status": "Open",
         "due_at": pd.Timestamp("2026-12-05 12:00"), "calendar_event_id": None, "sender_name": "Y",
         "sender_email": "y@x.example", "category": "Work", "action": "Reply required", "due_reason": "r"},
    ])


def test_event_plan_selects_open_items_and_places_overdue_at_next_half_hour():
    plan = calendar_client.plan_events(_cal_inbox(), NOW, ("High", "Medium"))
    assert [p.email_id for p in plan] == ["b", "a"]  # sorted by deadline; done/low excluded
    overdue = plan[0]
    assert overdue.overdue and overdue.start == datetime(2026, 12, 4, 10, 30) and overdue.mode == "update"
    assert plan[1].start == datetime(2026, 12, 4, 15, 0) and plan[1].mode == "create"


def test_event_body_is_safe():
    item = calendar_client.plan_events(_cal_inbox(), NOW)[1]
    body = calendar_client.build_event(item, _cal_inbox().iloc[0].to_dict(), TEST_ACCOUNT)
    assert "attendees" not in body
    assert body["summary"] == "[SmartInbox] Reply: Budget"
    assert body["transparency"] == "transparent" and body["status"] == "confirmed"
    assert body["reminders"]["overrides"][0]["minutes"] == 30
    assert body["start"]["dateTime"][:16] == "2026-12-04T15:00"


def test_calendar_preview_makes_no_calls():
    fake = FakeCalendar()
    plan = calendar_client.plan_events(_cal_inbox(), NOW)
    assert calendar_client.apply_event_plan(fake, plan, _cal_inbox(), TEST_ACCOUNT, dry_run=True) == {}
    assert fake.calls == []


def test_calendar_apply_updates_existing_and_never_sends_invites():
    fake = FakeCalendar()
    plan = calendar_client.plan_events(_cal_inbox(), NOW)
    result = calendar_client.apply_event_plan(fake, plan, _cal_inbox(), TEST_ACCOUNT, dry_run=False)
    assert [c[0] for c in fake.calls] == ["events.patch", "events.insert"]
    assert all(c[1]["sendUpdates"] == "none" for c in fake.calls)
    assert result["b"] == "evt-old" and result["a"].startswith("evt")


def test_calendar_recreates_event_you_deleted():
    fake = FakeCalendar(missing_event_ids={"evt-old"})
    plan = calendar_client.plan_events(_cal_inbox(), NOW)
    result = calendar_client.apply_event_plan(fake, plan, _cal_inbox(), TEST_ACCOUNT, dry_run=False)
    assert [c[0] for c in fake.calls] == ["events.patch", "events.insert", "events.insert"]
    assert result["b"] != "evt-old"


# ---------------- seeding the test inbox ----------------
def test_seed_emails_come_from_unseen_test_templates_and_recent_dates():
    df = seed_test_inbox.select_seed_emails(40, NOW)
    assert len(df) == 40 and (df.split == "test").all()
    assert not [c for c in df.columns if c.startswith("true_")]
    assert df.received_at.min() >= pd.Timestamp(NOW) - pd.Timedelta(days=3, minutes=10)
    assert df.received_at.max() < pd.Timestamp(NOW)


def test_seed_message_format_and_import_call():
    row = seed_test_inbox.select_seed_emails(1, NOW).iloc[0].to_dict()
    raw = seed_test_inbox.build_raw_message(row, TEST_ACCOUNT)
    msg = message_from_bytes(base64.urlsafe_b64decode(raw))
    assert msg["To"] == TEST_ACCOUNT and msg["X-SmartInbox-Synthetic"] == "true"
    assert msg["Subject"] == row["subject"]
    fake = FakeGmail()
    assert seed_test_inbox.import_emails(fake, pd.DataFrame([row]), TEST_ACCOUNT, "L5") == 1
    call = fake.calls[0][1]
    assert call["body"]["labelIds"] == ["INBOX", "UNREAD", "L5"]
    assert call["internalDateSource"] == "dateHeader" and call["neverMarkSpam"] is True


def test_seed_script_refuses_wrong_account(monkeypatch, capsys):
    import smartinbox.gmail_auth as auth
    monkeypatch.setattr(auth, "load_credentials", lambda: object())
    monkeypatch.setattr(auth, "build_services", lambda creds: (FakeGmail(account="me@personal.com"), None))
    assert seed_test_inbox.main(["--yes"]) == 1
    assert "STOPPED" in capsys.readouterr().out


def test_seed_script_stops_when_not_connected(monkeypatch, capsys):
    import smartinbox.gmail_auth as auth
    monkeypatch.setattr(auth, "load_credentials", lambda: None)
    assert seed_test_inbox.main(["--yes"]) == 1
    assert "connect_gmail" in capsys.readouterr().out


def test_google_status_reports_missing_setup(monkeypatch, tmp_path):
    from smartinbox import config
    monkeypatch.setattr(config, "CREDENTIALS_FILE", tmp_path / "credentials.json")
    monkeypatch.setattr(config, "TOKEN_FILE", tmp_path / "token.json")
    status = services.google_status()
    assert not status.ready and not status.has_credentials_file and status.test_account == TEST_ACCOUNT
    monkeypatch.setenv("SMARTINBOX_DEMO_MODE", "true")
    assert services.google_status().running_in_cloud


def test_our_google_calls_match_the_official_api_definitions():
    """Build (but do not send) each real request from Google's bundled API definitions.

    This catches typos in method or parameter names that the fake services
    could not notice. No network is used.
    """
    from googleapiclient.discovery import build

    gmail = build("gmail", "v1", developerKey="offline", cache_discovery=False, static_discovery=True)
    cal = build("calendar", "v3", developerKey="offline", cache_discovery=False, static_discovery=True)
    msgs = gmail.users().messages()
    requests = [
        msgs.list(userId="me", q="in:inbox", maxResults=10, pageToken=None),
        msgs.get(userId="me", id="m1", format="full"),
        msgs.batchModify(userId="me", body={"ids": ["m1"], "addLabelIds": [], "removeLabelIds": []}),
        msgs.import_(userId="me", body={"raw": "x"}, internalDateSource="dateHeader",
                     neverMarkSpam=True, processForCalendar=False),
        gmail.users().labels().list(userId="me"),
        gmail.users().labels().create(userId="me", body={"name": "SmartInbox"}),
        gmail.users().threads().get(userId="me", id="t1", format="metadata", metadataHeaders=["Date"]),
        gmail.users().getProfile(userId="me"),
        cal.events().insert(calendarId="primary", body={}, sendUpdates="none"),
        cal.events().patch(calendarId="primary", eventId="e1", body={}, sendUpdates="none"),
    ]
    assert all(r.uri.startswith("https://") for r in requests)
    assert "sendUpdates=none" in requests[-1].uri and "sendUpdates=none" in requests[-2].uri
