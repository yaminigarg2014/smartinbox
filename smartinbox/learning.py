"""Human-in-the-loop analysis: automation trade-off, learning from reviews, and robustness.

Three questions a manager would ask, each answered with MEASURED numbers on synthetic data:

1. automation_curve   - "If we let SmartInbox act on its own more often, how many more mistakes
                         slip through unchecked?" (the confidence-threshold trade-off)
2. retrain_and_compare - "Does the model get better when people confirm or correct its decisions?"
                         (retrain with reviewed emails, then compare before/after on emails that
                         were NOT used for training)
3. typo_stress_test   - "Does it still work when emails are written carelessly?"
                         (accuracy as random typos are added)

Nothing here changes the app's settings or the database; the page decides what to do with the result.
"""

from __future__ import annotations

import random

import numpy as np
import pandas as pd

from smartinbox import config
from smartinbox.classifier import SmartInboxModel
from smartinbox.pipeline import analyse

THRESHOLDS = [round(x, 2) for x in np.arange(0.0, 0.96, 0.05)]
TYPO_RATES = [0.0, 0.05, 0.10, 0.20]


# ---------------------------------------------------------------------------
# 1. Automation vs human review
# ---------------------------------------------------------------------------
def review_flags(pred: pd.DataFrame, threshold: float) -> pd.Series:
    """Which emails would go to the Review Queue at a given category-confidence threshold.

    Mirrors classifier.combine exactly: a rule/model disagreement always goes to review; when no
    rule matched, the email goes to review if the model's confidence is below the threshold.
    Action uncertainty (its own fixed threshold) is kept as it is in the app.
    """
    no_rule = pred["rule_category"].isna()
    disagree = ~no_rule & (pred["rule_category"] != pred["ml_category"])
    low_conf = no_rule & (pred["category_confidence"] < threshold)
    action_unsure = pred["review_reason"].fillna("").str.contains("action uncertain")
    return disagree | low_conf | action_unsure


def automation_curve(pred: pd.DataFrame, thresholds: list[float] | None = None) -> pd.DataFrame:
    """For each threshold: share handled automatically, and how often those automatic decisions are right.

    `pred` must hold hybrid predictions plus the true labels (true_category, true_action).
    """
    correct = (pred["category"] == pred["true_category"]) & (pred["action"] == pred["true_action"])
    rows = []
    for t in thresholds or THRESHOLDS:
        auto = ~review_flags(pred, t)
        n = len(pred)
        rows.append({
            "threshold": t,
            "automation_rate": auto.mean(),
            "auto_accuracy": correct[auto].mean() if auto.any() else float("nan"),
            "unchecked_errors_per_100": 100 * (auto & ~correct).sum() / n,
            "reviews_per_100": 100 * (~auto).sum() / n,
        })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# 2. Learning from the Review Queue
# ---------------------------------------------------------------------------
def reviewed_examples(inbox: pd.DataFrame) -> pd.DataFrame:
    """Emails a person confirmed or corrected, turned into labelled training examples.

    After a review, the stored category/action/priority ARE the person's labels.
    """
    done = inbox[inbox["reviewed"] == 1]
    return pd.DataFrame({
        "email_id": done["email_id"], "sender_name": done["sender_name"],
        "sender_email": done["sender_email"], "subject": done["subject"], "body": done["body"],
        "received_at": done["received_at"],
        "true_category": done["category"], "true_action": done["action"], "true_priority": done["priority"],
    }).reset_index(drop=True)


def simulated_review(inbox: pd.DataFrame, answer_key: pd.DataFrame) -> pd.DataFrame:
    """SIMULATION (synthetic data only): a person reviews every email still in the queue and labels
    it exactly like the synthetic answer key. Used to show the learning loop at scale."""
    queue = inbox[inbox["needs_review"] & (inbox["reviewed"] == 0)]
    key = answer_key.set_index("email_id")[["true_category", "true_action", "true_priority"]]
    queue = queue[queue["email_id"].isin(key.index)]
    out = queue[["email_id", "sender_name", "sender_email", "subject", "body", "received_at"]].copy()
    return out.join(key, on="email_id").reset_index(drop=True)


def _score(model: SmartInboxModel, emails: pd.DataFrame) -> dict:
    pred = analyse(emails, model, vips=config.DEFAULT_VIP_SENDERS)
    true_high = pred["true_priority"] == "High"
    return {
        "Category accuracy": (pred["category"] == pred["true_category"]).mean(),
        "Action accuracy": (pred["action"] == pred["true_action"]).mean(),
        "Priority accuracy": (pred["priority"] == pred["true_priority"]).mean(),
        "High-priority recall": ((pred["priority"] == "High") & true_high).sum() / true_high.sum()
        if true_high.any() else float("nan"),
        "Sent to Review Queue": pred["needs_review"].astype(bool).mean(),
    }


def retrain_and_compare(extra: pd.DataFrame, data: pd.DataFrame | None = None,
                        challenge: pd.DataFrame | None = None) -> dict:
    """Train once without and once with the reviewed examples, then measure both.

    Fair comparison: any reviewed email that belongs to the test set is REMOVED from the test set
    for both models, so the retrained model is never scored on an email it learned from.
    """
    data = data if data is not None else pd.read_csv(config.SYNTHETIC_CSV)
    challenge = challenge if challenge is not None else pd.read_csv(config.CHALLENGE_CSV)
    train = data[data["split"] == "train"]
    test = data[(data["split"] == "test") & ~data["email_id"].isin(extra["email_id"])]
    extra_rows = extra.assign(template_id="REVIEWED", split="train")
    before = SmartInboxModel().fit(train)
    after = SmartInboxModel().fit(pd.concat([train, extra_rows], ignore_index=True))
    rows = []
    for set_name, emails in [(f"Test set ({len(test)} emails)", test),
                             (f"Challenge set ({len(challenge)} emails)", challenge)]:
        b, a = _score(before, emails), _score(after, emails)
        for metric in b:
            rows.append({"Measured on": set_name, "Metric": metric, "Before": b[metric], "After": a[metric],
                         "Change (points)": 100 * (a[metric] - b[metric])})
    return {"table": pd.DataFrame(rows), "model": after, "n_examples": len(extra),
            "n_train_before": len(train), "n_test_used": len(test)}


# ---------------------------------------------------------------------------
# 3. Robustness to typos
# ---------------------------------------------------------------------------
def add_typos(text: str, rate: float, rng: random.Random) -> str:
    """Make each word (longer than 3 letters) carry a typo with probability `rate`:
    two letters swapped, a letter dropped, or a letter doubled."""
    words = text.split(" ")
    for i, w in enumerate(words):
        if len(w) > 3 and w.isalpha() and rng.random() < rate:
            j = rng.randrange(1, len(w) - 1)
            kind = rng.randrange(3)
            if kind == 0:
                w = w[:j] + w[j + 1] + w[j] + w[j + 2:]
            elif kind == 1:
                w = w[:j] + w[j + 1:]
            else:
                w = w[:j] + w[j] + w[j:]
            words[i] = w
    return " ".join(words)


def typo_stress_test(model: SmartInboxModel, emails: pd.DataFrame, rates: list[float] | None = None,
                     seed: int = config.RANDOM_SEED) -> pd.DataFrame:
    """Accuracy on the same emails as more and more typos are added (subject and body)."""
    rows = []
    for rate in rates or TYPO_RATES:
        rng = random.Random(seed)
        noisy = emails.copy()
        noisy["subject"] = [add_typos(s, rate, rng) for s in noisy["subject"].fillna("")]
        noisy["body"] = [add_typos(b, rate, rng) for b in noisy["body"].fillna("")]
        scores = _score(model, noisy)
        rows.append({"Words with a typo": f"{rate:.0%}", **scores})
    return pd.DataFrame(rows)
