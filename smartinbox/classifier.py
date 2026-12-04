"""Category and action classification: rules + machine learning ("hybrid").

How a decision is made for each email
-------------------------------------
1. ML model: TF-IDF turns the text into word weights, and Logistic Regression
   gives a probability for every label. The highest one is the ML answer.
2. Rules: a few high-precision patterns (for example an "Unsubscribe" footer
   means Promotions). Most emails match no rule.
3. Combining them:
   * no rule fired        -> use the ML answer and its probability
   * rule agrees with ML  -> use it, with high confidence
   * rule disagrees       -> use the rule's answer (rules are designed to be
                             precise) and send the email to the Review Queue
   * low ML confidence    -> send the email to the Review Queue
4. Every decision comes with a plain-English reason.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline

from smartinbox import config
from smartinbox.actions import action_rule
from smartinbox.text_utils import (clean_subject, is_marketing_sender, model_text,
                                   pretty_feature)

# ---------------------------------------------------------------------------
# Category rules (high precision, low coverage)
# ---------------------------------------------------------------------------
_CALENDAR_SUBJECT = re.compile(
    r"^(invitation|updated invitation|accepted|declined|tentative|"
    r"canceled event|cancelled event)\b", re.IGNORECASE)
_UNSUBSCRIBE = re.compile(r"\bunsubscribe\b", re.IGNORECASE)
_TICKET = re.compile(r"\b(ticket|case)\s*(#|no\.?|number)?\s*\d{4,}", re.IGNORECASE)
_FINANCE_DOC = re.compile(
    r"\b(inv-\d+|invoices?|payslip|purchase order|po-\d+|expense (claim|report)|"
    r"remittance|bank statement|monthly statement|your statement)\b", re.IGNORECASE)


def category_rule(subject: str, body: str, sender_email: str) -> tuple[str | None, str]:
    """Return (category, reason) if a high-precision rule fires, else (None, '')."""
    subj = clean_subject(subject)
    text = f"{subj} {body}"
    if _CALENDAR_SUBJECT.search(subj):
        return "Meetings", "subject looks like a calendar invitation or response"
    if _TICKET.search(text):
        return "Customer Support", "mentions a support ticket or case number"
    if _UNSUBSCRIBE.search(body or "") or is_marketing_sender(sender_email):
        return "Promotions", "has an unsubscribe link or a marketing sender address"
    if _FINANCE_DOC.search(text):
        return "Finance", "mentions a finance document (invoice, payslip, statement...)"
    return None, ""


# ---------------------------------------------------------------------------
# The ML part
# ---------------------------------------------------------------------------
def make_text_model() -> Pipeline:
    """TF-IDF features + Logistic Regression. Small, fast, free and explainable.

    Two kinds of features are combined:
      * words and word pairs ("invoice", "pick a" ...) – easy to explain
      * character fragments ("invoi", "sched") – cope better with typos and
        word variants. In training-data cross-validation this raised category
        accuracy from 68% to 74% (see docs/model_results.md).
    """
    return Pipeline([
        ("features", FeatureUnion([
            ("words", TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True,
                                      strip_accents="unicode")),
            ("chars", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2,
                                      sublinear_tf=True)),
        ])),
        ("clf", LogisticRegression(max_iter=3000, C=5.0, class_weight="balanced")),
    ])


def word_matrix(pipe: Pipeline, texts: list[str]):
    """Word-feature values for many emails at once (used to explain decisions)."""
    words: TfidfVectorizer = pipe.named_steps["features"].transformer_list[0][1]
    return words.transform(texts).tocsr()


def top_terms(pipe: Pipeline, word_row, label: str, n: int = 3) -> list[str]:
    """The WORDS in one email that pushed the model most towards `label`.

    `word_row` is one row of `word_matrix`. Only word features are used
    (character fragments are not readable). The word features come first
    in the combined feature list, so their weights are the first columns
    of the model's coefficient table.
    """
    words: TfidfVectorizer = pipe.named_steps["features"].transformer_list[0][1]
    clf: LogisticRegression = pipe.named_steps["clf"]
    n_words = len(words.vocabulary_)
    weights = clf.coef_[list(clf.classes_).index(label), :n_words]
    contributions = word_row.multiply(weights).tocsr()
    if contributions.nnz == 0:
        return []
    names = words.get_feature_names_out()
    order = np.argsort(contributions.data)[::-1]
    shown = []
    for i in order:  # strongest first; skip filler words so the explanation stays meaningful
        if contributions.data[i] <= 0 or len(shown) == n:
            break
        raw = names[contributions.indices[i]]
        if not all(word in EXPLANATION_STOP_WORDS for word in raw.split()):
            shown.append(pretty_feature(raw))
    return shown


# Filler words that carry no meaning on their own. They are still USED by the model; they are only
# left out of the "Key words" shown to people (e.g. 'can you' or 'the' explain nothing).
EXPLANATION_STOP_WORDS = frozenset(ENGLISH_STOP_WORDS) | {"hi", "hello", "dear", "thanks", "thank", "regards",
                                                         "best", "alex", "morgan", "let", "know", "just"}


@dataclass
class Decision:
    label: str
    confidence: float
    needs_review: bool
    reason: str
    source: str  # "rule+ml", "rule", "ml"


def combine(rule_label: str | None, rule_reason: str, ml_label: str, ml_probs: dict[str, float],
            threshold: float, ml_terms: list[str], on_disagree: str = "rule",
            review_on_disagree: bool = True) -> Decision:
    """Merge the rule answer and the ML answer into one decision.

    review_on_disagree=True  (category): a disagreement goes to the Review Queue.
    review_on_disagree=False (action):   the rule simply wins, because the
        action rules were measured to be far more reliable than the action
        model (see docs/model_results.md).
    """
    ml_conf = ml_probs[ml_label]
    terms_text = (" Key words: " + ", ".join(ml_terms) + ".") if ml_terms else ""
    if rule_label is None:
        review = ml_conf < threshold
        reason = f"No rule matched; model is {ml_conf:.0%} confident.{terms_text}"
        return Decision(ml_label, ml_conf, review, reason, "ml")
    if rule_label == ml_label:
        conf = max(ml_conf, 0.90)
        return Decision(rule_label, conf, False,
                        f"Rule ({rule_reason}) and model agree.{terms_text}", "rule+ml")
    if not review_on_disagree:
        return Decision(rule_label, config.RULE_ONLY_CONFIDENCE, False,
                        f"Rule: {rule_reason} (model suggested {ml_label}).", "rule")
    # Rule and model disagree: a person should check.
    chosen = rule_label if on_disagree == "rule" else ml_label
    conf = ml_probs.get(chosen, 0.0)
    reason = (f"Rule says {rule_label} ({rule_reason}) but the model says {ml_label} "
              f"({ml_conf:.0%}).{terms_text}")
    return Decision(chosen, conf, True, reason, "rule" if chosen == rule_label else "ml")


class SmartInboxModel:
    """Two classifiers (category and action) wrapped with their rules."""

    def __init__(self, category_on_disagree: str = "rule", action_on_disagree: str = "rule"):
        self.category_model = make_text_model()
        self.action_model = make_text_model()
        self.category_on_disagree = category_on_disagree
        self.action_on_disagree = action_on_disagree
        self.fitted = False

    @staticmethod
    def _texts(df: pd.DataFrame) -> list[str]:
        return [model_text(s, b, e) for s, b, e in
                zip(df["subject"].fillna(""), df["body"].fillna(""), df["sender_email"].fillna(""))]

    def fit(self, df: pd.DataFrame) -> "SmartInboxModel":
        """Train on a DataFrame that has true_category and true_action columns."""
        texts = self._texts(df)
        self.category_model.fit(texts, df["true_category"])
        self.action_model.fit(texts, df["true_action"])
        self.fitted = True
        return self

    def predict(self, df: pd.DataFrame, use_rules: bool = True, use_ml: bool = True) -> pd.DataFrame:
        """Classify emails. `use_rules`/`use_ml` exist only for the evaluation baselines."""
        texts = self._texts(df)
        cat_probs = self.category_model.predict_proba(texts)
        act_probs = self.action_model.predict_proba(texts)
        cat_classes = list(self.category_model.named_steps["clf"].classes_)
        act_classes = list(self.action_model.named_steps["clf"].classes_)
        cat_words = word_matrix(self.category_model, texts)  # for the "Key words" explanations
        act_words = word_matrix(self.action_model, texts)

        rows = []
        for i, (subject, body, sender) in enumerate(
                zip(df["subject"].fillna(""), df["body"].fillna(""), df["sender_email"].fillna(""))):
            cat_p = dict(zip(cat_classes, cat_probs[i]))
            act_p = dict(zip(act_classes, act_probs[i]))
            ml_cat = max(cat_p, key=cat_p.get)
            ml_act = max(act_p, key=act_p.get)

            rule_cat, rule_cat_reason = category_rule(subject, body, sender) if use_rules else (None, "")
            rule_act, rule_act_reason = action_rule(subject, body, sender) if use_rules else (None, "")

            if not use_ml:  # rules-only baseline: fall back to the most common label
                cat = Decision(rule_cat or "Work", 1.0 if rule_cat else 0.0, rule_cat is None,
                               rule_cat_reason or "no rule fired", "rule")
                act = Decision(rule_act or "Reply required", 1.0 if rule_act else 0.0, rule_act is None,
                               rule_act_reason or "no rule fired", "rule")
            else:
                cat = combine(rule_cat, rule_cat_reason, ml_cat, cat_p,
                              config.CATEGORY_CONFIDENCE_THRESHOLD,
                              top_terms(self.category_model, cat_words[i], ml_cat),
                              self.category_on_disagree)
                act = combine(rule_act, rule_act_reason, ml_act, act_p,
                              config.ACTION_CONFIDENCE_THRESHOLD,
                              top_terms(self.action_model, act_words[i], ml_act),
                              self.action_on_disagree, review_on_disagree=False)

            review_reasons = []
            if cat.needs_review:
                review_reasons.append("category uncertain")
            if act.needs_review:
                review_reasons.append("action uncertain")
            rows.append({
                "category": cat.label, "category_confidence": round(cat.confidence, 3),
                "category_reason": cat.reason, "category_source": cat.source,
                "ml_category": ml_cat, "rule_category": rule_cat,
                "action": act.label, "action_confidence": round(act.confidence, 3),
                "action_reason": act.reason, "action_source": act.source,
                "ml_action": ml_act, "rule_action": rule_act,
                "needs_review": bool(review_reasons),
                "review_reason": ", ".join(review_reasons),
            })
        return pd.DataFrame(rows, index=df.index)


def train_default_model() -> SmartInboxModel:
    """Train on the TRAINING split of the synthetic data (the test split is never used)."""
    df = pd.read_csv(config.SYNTHETIC_CSV)
    return SmartInboxModel().fit(df[df["split"] == "train"])
