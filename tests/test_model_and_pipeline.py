"""The hybrid model, the full pipeline, replies and the evaluation."""

from datetime import datetime

import pandas as pd
import pytest

from smartinbox import config, evaluate
from smartinbox.classifier import combine
from smartinbox.pipeline import analyse
from smartinbox.reply_suggester import format_due, greeting_name, suggest_reply


def _email(subject, body, sender="tom.becker@meridian.example", name="Tom Becker"):
    return pd.DataFrame([{"email_id": "X1", "sender_name": name, "sender_email": sender,
                          "subject": subject, "body": body, "received_at": "2026-12-03T09:00"}])


def test_combine_logic():
    probs = {"Work": 0.7, "Finance": 0.3}
    assert combine(None, "", "Work", probs, 0.4, []).needs_review is False
    assert combine(None, "", "Work", {"Work": 0.35, "Finance": 0.3}, 0.4, []).needs_review is True
    agree = combine("Work", "r", "Work", probs, 0.4, [])
    assert agree.confidence >= 0.9 and not agree.needs_review
    disagree = combine("Finance", "r", "Work", probs, 0.4, [])
    assert disagree.label == "Finance" and disagree.needs_review
    rule_wins = combine("Finance", "r", "Work", probs, 0.4, [], review_on_disagree=False)
    assert rule_wins.label == "Finance" and not rule_wins.needs_review


def test_pipeline_adds_every_column(model):
    out = analyse(_email("Board pack", "Can you send the summary before 3pm today?",
                         "priya.raman@meridian.example", "Priya Raman"), model)
    row = out.iloc[0]
    for col in ["category", "category_confidence", "category_reason", "action", "priority",
                "priority_score", "priority_reason", "due_at", "due_reason", "needs_review"]:
        assert col in out.columns
    assert row.action == "Reply required"
    assert row.priority == "High"  # VIP + same-day deadline
    assert row.due_at == pd.Timestamp("2026-12-03 15:00")


def test_obvious_emails_are_classified_sensibly(model):
    promo = analyse(_email("50% off this weekend", "Shop now. Unsubscribe", "deals@shopnest.example",
                           "ShopNest"), model).iloc[0]
    assert (promo.category, promo.priority, promo.action) == ("Promotions", "Low", "No action")
    invite = analyse(_email("Invitation: Atlas kick-off @ Mon 10:00",
                            "You have been invited. Please accept or decline the invitation."), model).iloc[0]
    assert invite.category == "Meetings" and invite.action == "Meeting/scheduling action"


def test_pipeline_rejects_missing_columns(model):
    with pytest.raises(ValueError):
        analyse(pd.DataFrame([{"subject": "x"}]), model)


def test_pipeline_handles_empty_and_odd_emails(model):
    df = pd.DataFrame([
        {"email_id": "A", "sender_name": "", "sender_email": "", "subject": "", "body": "",
         "received_at": "2026-12-03T09:00"},
        {"email_id": "B", "sender_name": "José", "sender_email": "jose@example.org", "subject": "Ação urgente 🚀",
         "body": "Olá! " * 2000, "received_at": "2026-12-03T09:00"},
    ])
    out = analyse(df, model)
    assert len(out) == 2 and out.category.isin(config.CATEGORIES).all()
    assert analyse(df.iloc[0:0], model).empty


def test_reply_suggestions_have_no_unfilled_placeholders():
    now = datetime(2026, 12, 4, 10, 0)
    for action in config.ACTIONS:
        for category in config.CATEGORIES:
            text = suggest_reply({"action": action, "category": category, "sender_name": "Tom Becker",
                                  "sender_email": "tom@x.example", "subject": "Re: Atlas",
                                  "due_at": pd.Timestamp("2026-12-04 17:00"),
                                  "received_at": pd.Timestamp("2026-12-04 09:00")},
                                 your_name="Alex", now=now)
            assert "{" not in text and "}" not in text
            if action in config.ACTIONS_NEEDING_RESPONSE:
                assert text.startswith("Hi Tom,") and text.endswith("Alex")


def test_reply_helpers():
    assert greeting_name("CloudVault Billing", "billing@cloudvault.example") == "there"
    assert greeting_name("Accounts", "finance-noreply@x.example") == "there"
    assert greeting_name("Emma Walsh", "emma@x.example") == "Emma"
    now = datetime(2026, 12, 4, 10, 0)
    assert format_due(pd.Timestamp("2026-12-04 17:00"), now) == "today at 17:00"
    assert format_due(pd.Timestamp("2026-12-05 10:00"), now) == "tomorrow at 10:00"
    assert format_due(None, now) == "the end of the week"


@pytest.fixture(scope="module")
def results():
    return evaluate.run_evaluation(include_cv=False)


def test_evaluation_beats_baselines(results):
    """The hybrid must clearly beat the majority-class baseline (sanity check, not a target)."""
    for set_name in ["test", "challenge"]:
        v = results[set_name]["variants"]
        hybrid, base = v["Hybrid (used by the app)"], v["Majority class (baseline)"]
        for task in ["category", "action", "priority"]:
            assert hybrid[task]["accuracy"] > base[task]["accuracy"] + 0.15
        assert hybrid["high_recall"] >= 0.75


def test_evaluation_reports_review_rate(results):
    assert 0 < results["test"]["review_rate"] < 0.5
    assert results["dataset"]["test"] > 100 and results["dataset"]["challenge"] == 42
