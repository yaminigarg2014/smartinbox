"""Automation trade-off, learning from reviews, typo robustness and readable explanations."""

import random
import re

import pandas as pd
import pytest

from smartinbox import config, database, evaluate, learning, services
from smartinbox.classifier import EXPLANATION_STOP_WORDS


@pytest.fixture(scope="module")
def evaluation():
    return evaluate.run_evaluation(include_cv=False)


@pytest.fixture()
def synthetic_inbox(model):
    conn = database.connect()
    services.load_synthetic(conn, model)
    return conn, database.load_inbox(conn, "synthetic")


# ---------------------------------------------------------------- automation trade-off
def test_review_flags_match_the_app_at_its_own_setting(evaluation):
    for set_name in ("test", "challenge"):
        pred = evaluation[set_name]["predictions"]
        flags = learning.review_flags(pred, config.CATEGORY_CONFIDENCE_THRESHOLD)
        assert (flags == pred["needs_review"].astype(bool)).all()


def test_automation_curve_trade_off(evaluation):
    curve = learning.automation_curve(evaluation["test"]["predictions"])
    assert list(curve["threshold"]) == learning.THRESHOLDS
    # a higher bar never automates MORE emails, and every email is either automatic or reviewed
    assert curve["automation_rate"].is_monotonic_decreasing
    assert ((curve["automation_rate"] * 100 + curve["reviews_per_100"]).round(6) == 100).all()
    # at the app setting the numbers equal the measured review rate
    at_app = curve[curve["threshold"] == config.CATEGORY_CONFIDENCE_THRESHOLD].iloc[0]
    assert at_app["automation_rate"] == pytest.approx(1 - evaluation["test"]["review_rate"])
    # a stricter bar leaves fewer unchecked mistakes
    assert curve["unchecked_errors_per_100"].iloc[-1] <= curve["unchecked_errors_per_100"].iloc[0]


# ---------------------------------------------------------------- learning from reviews
def test_reviewed_examples_use_the_persons_labels(synthetic_inbox):
    conn, inbox = synthetic_inbox
    first, second = inbox["email_id"].iloc[0], inbox["email_id"].iloc[1]
    database.apply_correction(conn, first, "Personal", "Low", "No action")
    database.accept_prediction(conn, second)
    examples = learning.reviewed_examples(database.load_inbox(conn, "synthetic"))
    assert set(examples["email_id"]) == {first, second}
    row = examples.set_index("email_id").loc[first]
    assert (row["true_category"], row["true_priority"], row["true_action"]) == ("Personal", "Low", "No action")


def test_simulated_review_labels_the_queue_with_the_answer_key(synthetic_inbox):
    _, inbox = synthetic_inbox
    key = pd.read_csv(config.SYNTHETIC_CSV)
    sim = learning.simulated_review(inbox, key)
    queue = inbox[inbox["needs_review"] & (inbox["reviewed"] == 0)]
    assert len(sim) == len(queue) > 0
    truth = key.set_index("email_id").loc[sim["email_id"], "true_category"].tolist()
    assert sim["true_category"].tolist() == truth


def test_retrain_never_scores_on_emails_it_learned_from(synthetic_inbox):
    _, inbox = synthetic_inbox
    data = pd.read_csv(config.SYNTHETIC_CSV)
    extra = learning.simulated_review(inbox, data)
    n_test = (data["split"] == "test").sum()
    n_extra_in_test = data[data["email_id"].isin(extra["email_id"])]["split"].eq("test").sum()
    out = learning.retrain_and_compare(extra, data=data)
    assert out["n_examples"] == len(extra)
    assert out["n_test_used"] == n_test - n_extra_in_test
    table = out["table"]
    assert len(table) == 10 and set(table["Metric"]) >= {"Category accuracy", "High-priority recall"}
    assert (table["Change (points)"].round(6) == (100 * (table["After"] - table["Before"])).round(6)).all()


# ---------------------------------------------------------------- robustness
def test_add_typos_is_repeatable_and_only_touches_longer_words():
    text = "Please send the board pack by Friday at 3pm"
    assert learning.add_typos(text, 0.0, random.Random(1)) == text
    a = learning.add_typos(text, 1.0, random.Random(1))
    b = learning.add_typos(text, 1.0, random.Random(1))
    assert a == b and a != text
    for before, after in zip(text.split(), a.split()):
        if len(before) <= 3 or not before.isalpha():
            assert before == after


def test_typo_stress_test_starts_from_the_clean_result(model):
    data = pd.read_csv(config.CHALLENGE_CSV)
    table = learning.typo_stress_test(model, data)
    assert list(table["Words with a typo"]) == ["0%", "5%", "10%", "20%"]
    clean = learning._score(model, data)
    assert table.iloc[0]["Category accuracy"] == pytest.approx(clean["Category accuracy"])
    assert table["High-priority recall"].min() >= 0.9  # urgent emails are still caught with typos


# ---------------------------------------------------------------- readable explanations
def test_key_words_never_list_only_filler_words(model):
    df = pd.DataFrame({"subject": ["Can you send it?", "Quick question"],
                       "body": ["Hi Alex, can you send the report to me by Friday? Thanks",
                                "Hello, could you let me know if we can meet on Monday?"],
                       "sender_email": ["sam@meridian.example", "kim@meridian.example"]})
    pred = model.predict(df)
    for reason in list(pred["category_reason"]) + list(pred["action_reason"]):
        for term in re.findall(r"'([^']+)'", reason):
            assert not all(w in EXPLANATION_STOP_WORDS for w in term.split()), (term, reason)


# ---------------------------------------------------------------- AI key from Streamlit secrets
def test_ai_key_can_come_from_streamlit_secrets(monkeypatch):
    import streamlit
    monkeypatch.delenv("OPENROUTER_API_KEY")
    monkeypatch.setattr(config, "load_env_file", lambda *a, **k: None)
    monkeypatch.setattr(streamlit, "secrets", {"OPENROUTER_API_KEY": " sk-or-from-secrets "})
    assert config.ai_settings()[0] == "sk-or-from-secrets"
    # an explicit (even empty) environment variable wins, so tests and .env stay in control
    monkeypatch.setenv("OPENROUTER_API_KEY", "")
    assert config.ai_settings()[0] == ""
