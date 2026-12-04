"""Run every Streamlit page headlessly and check it works (no browser needed)."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from smartinbox import database

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["app.py", "views/transformation.py", "views/model_demo.py", "views/inbox.py", "views/review_queue.py", "views/timeline.py",
         "views/kpis.py",
         "views/gmail_calendar.py"]


def run(page: str) -> AppTest:
    return AppTest.from_file(str(ROOT / page), default_timeout=180).run()


@pytest.mark.parametrize("page", PAGES)
def test_page_runs_without_errors(page):
    at = run(page)
    assert not at.exception, at.exception[0].value if at.exception else ""
    assert not at.error


def test_home_page_analyses_an_example():
    at = run("views/model_demo.py")
    labels = [m.label for m in at.metric]
    assert {"Category", "Priority", "Action", "Reply by"} <= set(labels)


def test_typo_caption_never_presents_a_rise_as_a_gain():
    """Category accuracy happens to rise with 20% typos on the test set; the page must say that is noise."""
    from smartinbox import ui
    typo = ui.get_typo_test()["test"]
    rose = typo.iloc[-1]["Category accuracy"] > typo.iloc[0]["Category accuracy"]
    captions = " ".join(c.value for c in run("views/model_demo.py").caption)
    assert ("not a gain" in captions) == rose


def test_inbox_lists_synthetic_emails():
    at = run("views/inbox.py")
    assert any("Showing **600** of 600" in m.value for m in at.markdown)


def test_inbox_filter_by_priority():
    at = run("views/inbox.py")
    at.multiselect[1].select("High").run()
    shown = [m.value for m in at.markdown if m.value.startswith("Showing")][0]
    assert "of 600" in shown and "**600**" not in shown


def test_review_queue_save_removes_item():
    at = run("views/review_queue.py")
    waiting_before = at.metric[0].value
    at.button[0].click().run()  # first "Save (confirm or correct)" button
    assert not at.exception
    assert int(at.metric[0].value) == int(waiting_before) - 1
    assert int(at.metric[1].value) == 1


def test_gmail_page_in_demo_mode_never_connects(monkeypatch):
    monkeypatch.setenv("SMARTINBOX_DEMO_MODE", "true")
    at = run("views/gmail_calendar.py")
    assert any("online demo" in i.value for i in at.info)
    assert not at.button  # nothing to click


def test_gmail_page_without_setup_shows_checklist():
    at = run("views/gmail_calendar.py")
    assert any("Finish the checklist" in w.value for w in at.warning)


def test_gmail_page_full_flow_with_fake_google(monkeypatch):
    """Fetch -> preview -> typed confirmation -> labels applied -> calendar events, all against fakes."""
    from conftest import TEST_ACCOUNT, FakeCalendar, FakeGmail, gmail_message
    from smartinbox import services
    from smartinbox.gmail_client import GmailClient

    now_ms = int(__import__("time").time() * 1000)
    fake_gmail = FakeGmail([
        gmail_message("m1", "Approval needed today", "Can you approve the budget by end of day today?",
                      internal_ms=now_ms - 3_600_000),
        gmail_message("m2", "50% off", "Big sale. Unsubscribe", sender="Deals <deals@shop.example>",
                      internal_ms=now_ms - 7_200_000),
    ], labels={"INBOX": "INBOX", "UNREAD": "UNREAD"})
    fake_cal = FakeCalendar()
    monkeypatch.setattr(services, "google_status",
                        lambda: services.GoogleStatus(False, True, True, TEST_ACCOUNT))
    monkeypatch.setattr(services, "connect_google",
                        lambda: (GmailClient(fake_gmail), fake_cal, TEST_ACCOUNT, True, "Connected.", []))

    at = run("views/gmail_calendar.py")
    assert not at.exception
    assert any("Connected" in s.value for s in at.success)

    # 1. fetch (read-only)
    [b for b in at.button if "Fetch" in b.label][0].click().run()
    assert not at.exception
    assert fake_gmail.write_calls == []
    conn = database.connect()
    assert database.count_emails(conn, "gmail") == 2

    # 2. labels: the button stays disabled until the address is typed
    apply_btn = [b for b in at.button if "Apply labels" in b.label][0]
    assert apply_btn.disabled
    at.text_input(key="confirm_labels").input("wrong@gmail.com").run()
    assert [b for b in at.button if "Apply labels" in b.label][0].disabled
    at.text_input(key="confirm_labels").input(TEST_ACCOUNT).run()
    [b for b in at.button if "Apply labels" in b.label][0].click().run()
    assert not at.exception
    modify = [c for c in fake_gmail.calls if c[0] == "messages.batchModify"]
    assert modify, "labels should have been applied"
    assert {i for c in modify for i in c[1]["ids"]} == {"m1", "m2"}

    # 3. calendar: only the High-priority email with a deadline gets an event
    at.text_input(key="confirm_calendar").input(TEST_ACCOUNT).run()
    [b for b in at.button if "Add to Google Calendar" in b.label][0].click().run()
    assert not at.exception
    inserts = [c for c in fake_cal.calls if c[0] == "events.insert"]
    assert len(inserts) == 1 and "Approval needed today" in inserts[0][1]["body"]["summary"]
    assert database.load_inbox(conn, "gmail").set_index("email_id").loc["m1", "calendar_event_id"]


def test_ai_button_hidden_without_key():
    at = run("views/model_demo.py")
    assert not [b for b in at.button if "Draft with AI" in b.label]
    assert any("AI-written drafts" in c.value for c in at.caption)


def test_ai_draft_button_shows_ai_text(fake_openrouter):
    fake_openrouter.answers.append(
        (200, "Hi Priya,\n\nI'll send the revenue summary before 15:00 today.\n\nBest regards,\nAlex", "stop"))
    at = run("views/model_demo.py")
    [button] = [b for b in at.button if "Draft with AI" in b.label]
    button.click().run()
    assert not at.exception
    assert any("revenue summary before 15:00" in t.value for t in at.text_area)
    assert any("Written by AI" in s.value for s in at.success)
    assert len(fake_openrouter.requests) == 1


def test_kpi_page_shows_targets_and_estimates():
    at = run("views/kpis.py")
    assert not at.exception, at.exception[0].value if at.exception else ""
    table = at.table[0].value
    assert "Proposed target" in table.columns and len(table) == 10
    assert any("ESTIMATE" in w.value for w in at.warning)


def test_automation_tab_shows_measured_trade_off():
    at = run("views/kpis.py")
    labels = {m.label for m in at.metric}
    assert {"Handled automatically", "Correct when automatic", "Unchecked mistakes"} <= labels
    [slider] = [s for s in at.slider if s.label.startswith("Confidence SmartInbox needs")]
    before = [m.value for m in at.metric if m.label == "Handled automatically"][0]
    slider.set_value(0.9).run()
    after = [m.value for m in at.metric if m.label == "Handled automatically"][0]
    assert int(after.rstrip("%")) < int(before.rstrip("%"))  # stricter bar = less automation


def test_review_queue_simulation_compares_before_and_after():
    at = run("views/review_queue.py")
    [sim] = [b for b in at.button if b.label.startswith("Simulate")]
    sim.click().run()
    assert not at.exception
    assert any("SIMULATION" in m.value for m in at.markdown)
    assert at.table  # the before/after table
    assert not [b for b in at.button if b.label.startswith("Use the retrained")]  # simulations cannot be adopted


def test_review_then_retrain_then_adopt():
    at = run("views/review_queue.py")
    at.button[0].click().run()  # confirm the first queued email
    [retrain] = [b for b in at.button if b.label.startswith("Retrain with 1 ")]
    retrain.click().run()
    assert not at.exception and at.table
    [adopt] = [b for b in at.button if b.label.startswith("Use the retrained")]
    adopt.click().run()
    assert any("now used for new analyses" in s.value for s in at.success)
    assert at.session_state["adopted_model"] is not None
