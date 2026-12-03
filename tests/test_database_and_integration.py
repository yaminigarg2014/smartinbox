"""Database operations and the full CSV -> pipeline -> database -> Timeline flow."""

from datetime import datetime

import pandas as pd
import pytest

from smartinbox import config, database, services


@pytest.fixture
def loaded(model):
    conn = database.connect()
    services.load_synthetic(conn, model)
    return conn


def test_synthetic_load_stores_all_emails_without_answers(loaded):
    inbox = database.load_inbox(loaded, "synthetic")
    assert len(inbox) == config.SYNTHETIC_EMAIL_COUNT
    assert not [c for c in inbox.columns if c.startswith("true_") or c in ("flags", "template_id")]
    email_cols = [r[1] for r in loaded.execute("PRAGMA table_info(emails)")]
    assert not [c for c in email_cols if c.startswith("true_")]


def test_loading_twice_does_not_duplicate(loaded, model):
    assert services.load_synthetic(loaded, model) == 0
    assert database.count_emails(loaded, "synthetic") == config.SYNTHETIC_EMAIL_COUNT


def test_every_open_response_email_is_on_the_timeline(loaded):
    """Integration check: each email needing a response has a deadline, and nothing else does."""
    inbox = services.with_buckets(database.load_inbox(loaded, "synthetic"), config.SYNTHETIC_NOW)
    needs = inbox.action.isin(config.ACTIONS_NEEDING_RESPONSE)
    assert inbox[needs].due_at.notna().all()
    assert inbox[~needs].due_at.isna().all()
    tracked = inbox[inbox.due_at.notna()]
    assert set(tracked.bucket) <= {"Overdue", "Due today", "Upcoming", "Done"}
    assert len(tracked) == needs.sum()


def test_replied_synthetic_emails_start_as_done(loaded):
    csv = pd.read_csv(config.SYNTHETIC_CSV)
    inbox = database.load_inbox(loaded, "synthetic").set_index("email_id")
    replied_ids = csv[csv.is_replied == 1].email_id
    assert (inbox.loc[replied_ids, "status"] == "Done").all()


def test_correction_updates_labels_deadline_and_log(loaded):
    inbox = database.load_inbox(loaded, "synthetic")
    row = inbox[inbox.action == "Information only"].iloc[0]
    changed = database.apply_correction(loaded, row.email_id, "Finance", "High", "Reply required")
    assert "action" in changed
    after = database.load_inbox(loaded, "synthetic").set_index("email_id").loc[row.email_id]
    assert (after.category, after.priority, after.action) == ("Finance", "High", "Reply required")
    assert after.reviewed == 1 and not after.needs_review
    assert after.due_at == row.received_at + pd.Timedelta(hours=config.SLA_HOURS["High"])
    log = database.feedback_log(loaded)
    assert set(log[log.email_id == row.email_id].field) >= {"action"}


def test_accept_without_changes_is_logged(loaded):
    row = database.load_inbox(loaded, "synthetic").iloc[0]
    assert database.apply_correction(loaded, row.email_id, row.category, row.priority, row.action) == []
    assert "accepted" in set(database.feedback_log(loaded).field)


def test_reviewed_predictions_survive_reanalysis(loaded, model):
    row = database.load_inbox(loaded, "synthetic").iloc[0]
    database.apply_correction(loaded, row.email_id, "Personal", "Low", "No action")
    services.load_synthetic(loaded, model, force=False)  # no-op
    # simulate a re-fetch of the same email
    from smartinbox.email_source import CsvEmailSource
    from smartinbox.pipeline import analyse
    again = analyse(CsvEmailSource().fetch().head(50), model)
    database.save_analysed(loaded, again[again.email_id == row.email_id], "synthetic")
    kept = database.load_inbox(loaded, "synthetic").set_index("email_id").loc[row.email_id]
    assert kept.category == "Personal"


def test_status_changes(loaded):
    eid = database.load_inbox(loaded, "synthetic").iloc[0].email_id
    database.set_status(loaded, eid, "Done")
    assert database.load_inbox(loaded, "synthetic").set_index("email_id").loc[eid, "status"] == "Done"
    database.set_status(loaded, eid, "Open")
    assert database.load_inbox(loaded, "synthetic").set_index("email_id").loc[eid, "status"] == "Open"
    with pytest.raises(ValueError):
        database.set_status(loaded, eid, "Maybe")


def test_delete_source_only_touches_that_source(loaded, model):
    gm = pd.DataFrame([{"email_id": "g1", "sender_name": "A", "sender_email": "a@x.example",
                        "subject": "Hi", "body": "Can you call me?", "received_at": datetime(2026, 12, 3),
                        "is_replied": 0}])
    from smartinbox.pipeline import analyse
    database.save_analysed(loaded, analyse(gm, model), "gmail")
    assert database.count_emails(loaded, "gmail") == 1
    database.delete_source(loaded, "gmail")
    assert database.count_emails(loaded, "gmail") == 0
    assert database.count_emails(loaded, "synthetic") == config.SYNTHETIC_EMAIL_COUNT


def test_analyse_one(model):
    r = services.analyse_one(model, "Mum", "mum.morgan@example.net", "Please call me",
                             "Dad is in hospital, please call me.")
    assert r["category"] == "Personal" and r["priority"] == "High"
