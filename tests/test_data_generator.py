"""Data-quality checks for the synthetic dataset."""

import pandas as pd

from smartinbox import config
from smartinbox.data_generator import (SLOT_PATTERN, TEMPLATES, _slots, generate_emails,
                                       truth_priority)
import random


def test_same_seed_gives_same_data():
    assert generate_emails(n=120).equals(generate_emails(n=120))


def test_saved_csv_matches_generator():
    """The committed CSV is exactly what the generator produces (nothing hand-edited)."""
    saved = pd.read_csv(config.SYNTHETIC_CSV)
    fresh = generate_emails()
    assert len(saved) == len(fresh) == config.SYNTHETIC_EMAIL_COUNT
    assert list(saved.email_id) == list(fresh.email_id)
    assert list(saved.subject) == list(fresh.subject)


def test_ids_unique_and_labels_valid():
    df = generate_emails()
    assert df.email_id.is_unique
    assert set(df.true_category) == set(config.CATEGORIES)
    assert set(df.true_action) <= set(config.ACTIONS)
    assert set(df.true_priority) == set(config.PRIORITIES)


def test_category_mix_close_to_plan():
    shares = generate_emails().true_category.value_counts(normalize=True)
    for cat, expected in {"Work": 0.25, "Promotions": 0.25, "Personal": 0.10}.items():
        assert abs(shares[cat] - expected) < 0.03


def test_only_reserved_example_domains():
    df = generate_emails()
    domains = df.sender_email.str.split("@").str[1]
    assert domains.map(lambda d: d.endswith(".example") or d in {"example.net", "example.org"}).all()


def test_train_and_test_never_share_a_template():
    df = generate_emails()
    train_t = set(df[df.split == "train"].template_id)
    test_t = set(df[df.split == "test"].template_id)
    assert train_t and test_t and not (train_t & test_t)
    # every category appears in both splits
    assert set(df[df.split == "test"].true_category) == set(config.CATEGORIES)


def test_every_template_placeholder_can_be_filled():
    known = set(_slots(random.Random(0), "Test Person"))
    for t in TEMPLATES:
        for text in t.subjects + [t.body]:
            assert set(SLOT_PATTERN.findall(text)) <= known, t.tid


def test_no_unfilled_placeholders_in_output():
    df = generate_emails()
    assert not df.subject.str.contains(r"{\w+}").any()
    assert not df.body.str.contains(r"{\w+}").any()


def test_rubric_rules():
    R, F, M, I, N = config.ACTIONS
    assert truth_priority("Promotions", N, {"urgent", "deadline_soon"}, False) == "Low"
    assert truth_priority("Work", R, {"escalation"}, False) == "High"
    assert truth_priority("Work", R, {"vip"}, False) == "High"
    assert truth_priority("Work", R, set(), False) == "Medium"
    assert truth_priority("Work", I, {"vip"}, False) == "Low"
    assert truth_priority("Meetings", M, set(), True) == "Low"
    assert truth_priority("Personal", R, set(), False) == "Low"
    assert truth_priority("Personal", R, {"deadline_soon"}, False) == "Medium"
    assert truth_priority("Personal", R, {"emergency"}, False) == "High"
    assert truth_priority("Finance", I, {"security"}, False) == "Medium"


def test_challenge_set_is_separate_and_valid():
    ch = pd.read_csv(config.CHALLENGE_CSV)
    syn = pd.read_csv(config.SYNTHETIC_CSV)
    assert len(ch) == 42
    assert not set(ch.subject) & set(syn.subject)
    assert set(ch.true_category) == set(config.CATEGORIES)
    assert set(ch.true_action) == set(config.ACTIONS)
