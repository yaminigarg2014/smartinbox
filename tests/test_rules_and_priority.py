"""Category rules, action rules and the priority points system."""

import pytest

from smartinbox import config
from smartinbox.actions import action_rule
from smartinbox.classifier import category_rule
from smartinbox.priority import score_priority
from smartinbox.text_utils import clean_subject, is_marketing_sender, is_noreply, main_text

VIPS = {"boss@meridian.example"}


@pytest.mark.parametrize("subject, body, sender, expected", [
    ("Invitation: Kick-off @ Mon 10:00", "Please accept or decline", "a@meridian.example", "Meetings"),
    ("Re: Accepted: Sync", "Tom has accepted this invitation.", "a@meridian.example", "Meetings"),
    ("Update", "Your ticket #48213 has been updated.", "support@x.example", "Customer Support"),
    ("Sale", "50% off. Unsubscribe | Preferences", "shop@x.example", "Promotions"),
    ("Hello", "New products", "newsletter@x.example", "Promotions"),
    ("Invoice INV-12345", "Please approve", "ap@meridian.example", "Finance"),
    ("Statement of work", "Comments attached", "client@x.example", None),
    ("Lunch?", "Fancy lunch on Friday?", "friend@example.net", None),
])
def test_category_rules(subject, body, sender, expected):
    assert category_rule(subject, body, sender)[0] == expected


@pytest.mark.parametrize("subject, body, expected", [
    ("Accepted: Sync", "Tom has accepted this invitation.", "No action"),
    ("Out of office", "I am out of the office until Monday. For urgent matters call Mei.", "No action"),
    ("Payment", "We have received your payment of £200. Thank you.", "No action"),
    ("Sale", "Buy now. Unsubscribe", "No action"),
    ("Weekly digest", "Top stories this week. Unsubscribe", "Information only"),
    ("Thanks", "Hi Alex,\n\nThanks for the help yesterday!\n\nBest,\nTom", "No action"),
    ("Meet?", "Are you free this week to talk about Atlas?", "Meeting/scheduling action"),
    ("Invitation: Review", "You have been invited.", "Meeting/scheduling action"),
    ("Report", "Just following up on the report. Any news?", "Follow-up required"),
    ("OVERDUE", "Invoice INV-1 is 20 days overdue. Please pay.", "Follow-up required"),
    ("Slides", "Could you send me the slides?", "Reply required"),
    ("Status", "Here is this week's status. No action needed from you.", "Information only"),
    ("Hmm", "Ok.", None),
])
def test_action_rules(subject, body, expected):
    assert action_rule(subject, body, "someone@meridian.example")[0] == expected


def test_sign_off_thanks_is_not_a_thank_you_note():
    """'Thanks,' in a sign-off must not turn a request into 'No action' (a real bug we fixed)."""
    body = "Hi Alex,\n\nPlease cancel my subscription at the end of the month.\n\nThanks,\nOlivia"
    assert action_rule("Cancel", body, "o@x.example")[0] == "Reply required"
    assert main_text(body) == "Please cancel my subscription at the end of the month."


def test_text_helpers():
    assert clean_subject("Re: FWD: re: Hello") == "Hello"
    assert is_noreply("no-reply@bank.example") and is_noreply("alerts@bank.example")
    assert not is_noreply("tom@meridian.example")
    assert is_marketing_sender("deals@shop.example") and not is_marketing_sender("dealsmith@x.example")


def _score(body, category="Work", action="Reply required", sender="a@meridian.example", subject="Hi"):
    return score_priority(subject, body, sender, category, action, VIPS)


def test_plain_request_is_medium():
    assert _score("Could you review this?")[0] == "Medium"


def test_deadline_makes_request_high():
    label, score, reasons = _score("Could you review this by end of day?")
    assert label == "High" and score >= config.PRIORITY_HIGH_THRESHOLD
    assert any("deadline" in r for r in reasons)


def test_vip_only_counts_when_response_needed():
    assert _score("Can you check?", sender="boss@meridian.example")[0] == "High"
    assert _score("FYI only.", action="Information only", sender="boss@meridian.example")[0] == "Low"


def test_promotions_always_low_even_if_urgent():
    assert _score("URGENT! Offer ends today!", category="Promotions", action="No action")[0] == "Low"


def test_escalation_and_overdue_are_high():
    assert _score("I am very disappointed and will escalate this.")[0] == "High"
    assert _score("Invoice is overdue.", action="Follow-up required")[0] == "High"


def test_personal_emergency_high_but_casual_personal_low():
    assert _score("Dad is in hospital, call me.", category="Personal")[0] == "High"
    assert _score("Fancy dinner on Saturday?", category="Personal")[0] == "Low"


def test_out_of_office_with_urgent_word_stays_low():
    label, _, _ = _score("I am out of the office. For urgent matters contact Mei.", action="No action")
    assert label == "Low"


def test_security_alert_from_bank_is_medium():
    label, _, _ = _score("Unusual transaction on your card.", category="Finance", action="Information only",
                         sender="alerts@bank.example")
    assert label == "Medium"


def test_score_is_clipped_to_0_100():
    _, score, _ = _score("Sale!", category="Promotions", action="No action")
    assert score == 0
