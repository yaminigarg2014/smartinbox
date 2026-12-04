"""Model check: how well does SmartInbox agree with the synthetic labels?

IMPORTANT: every figure here is measured on SYNTHETIC emails whose labels
come from our own generator and rubric. They show the model working as
designed; they do NOT predict accuracy on a real inbox.

What is measured
  * Held-out TEST split: emails built from templates the model never saw.
  * CHALLENGE set: 42 hand-written emails in a different style.
  * Grouped 5-fold cross-validation on the training split (folds never share
    a template), to show how stable the ML model is.
  * Four variants for category and action: majority-class baseline,
    rules only, ML only and the hybrid actually used by the app.

Run with:  python -m smartinbox.evaluate     (writes docs/model_results.md)
"""

from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import GroupKFold

from smartinbox import config
from smartinbox.classifier import SmartInboxModel
from smartinbox.pipeline import analyse

VARIANTS = {
    "Majority class (baseline)": None,
    "Rules only": dict(use_rules=True, use_ml=False),
    "ML only": dict(use_rules=False, use_ml=True),
    "Hybrid (used by the app)": dict(use_rules=True, use_ml=True),
}


def label_metrics(y_true: pd.Series, y_pred: pd.Series, labels: list[str]) -> dict:
    """Accuracy, macro-F1, a per-class table and a confusion matrix."""
    report = classification_report(y_true, y_pred, labels=labels, output_dict=True, zero_division=0)
    per_class = pd.DataFrame(report).T.loc[labels, ["precision", "recall", "f1-score", "support"]]
    cm = pd.DataFrame(confusion_matrix(y_true, y_pred, labels=labels),
                      index=[f"true: {l}" for l in labels], columns=[f"pred: {l}" for l in labels])
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "macro_f1": f1_score(y_true, y_pred, labels=labels, average="macro", zero_division=0),
        "per_class": per_class,
        "confusion": cm,
        "n": len(y_true),
    }


def high_priority_stats(y_true: pd.Series, y_pred: pd.Series) -> dict:
    """Recall and precision for the High class (missing an urgent email is the costly error)."""
    true_high = y_true == "High"
    pred_high = y_pred == "High"
    tp = int((true_high & pred_high).sum())
    return {
        "high_recall": tp / true_high.sum() if true_high.sum() else float("nan"),
        "high_precision": tp / pred_high.sum() if pred_high.sum() else float("nan"),
        "n_true_high": int(true_high.sum()),
    }


def evaluate_on(model: SmartInboxModel, train: pd.DataFrame, test: pd.DataFrame) -> dict:
    """All variants on one test set."""
    out = {"variants": {}}
    for name, kwargs in VARIANTS.items():
        if kwargs is None:
            pred = test.copy()
            pred["category"] = train["true_category"].mode()[0]
            pred["action"] = train["true_action"].mode()[0]
            pred["priority"] = train["true_priority"].mode()[0]
            pred["needs_review"] = False
        else:
            pred = analyse(test, model, vips=config.DEFAULT_VIP_SENDERS, **kwargs)
        out["variants"][name] = {
            "category": label_metrics(test["true_category"], pred["category"], config.CATEGORIES),
            "action": label_metrics(test["true_action"], pred["action"], config.ACTIONS),
            "priority": label_metrics(test["true_priority"], pred["priority"], config.PRIORITIES),
            **high_priority_stats(test["true_priority"], pred["priority"]),
        }
        if name.startswith("Hybrid"):
            auto = ~pred["needs_review"].astype(bool)
            out["review_rate"] = 1 - auto.mean()
            both_ok = (pred["category"] == test["true_category"]) & (pred["action"] == test["true_action"])
            out["auto_accepted_accuracy"] = both_ok[auto].mean() if auto.any() else float("nan")
            out["review_queue_accuracy"] = both_ok[~auto].mean() if (~auto).any() else float("nan")
            out["predictions"] = pred
    return out


def grouped_cv(train: pd.DataFrame, folds: int = 5) -> dict:
    """Hybrid category/action accuracy across folds that never share a template."""
    cat_scores, act_scores, prio_scores = [], [], []
    for tr_idx, va_idx in GroupKFold(n_splits=folds).split(train, groups=train["template_id"]):
        tr, va = train.iloc[tr_idx], train.iloc[va_idx]
        pred = analyse(va, SmartInboxModel().fit(tr), vips=config.DEFAULT_VIP_SENDERS)
        cat_scores.append(accuracy_score(va["true_category"], pred["category"]))
        act_scores.append(accuracy_score(va["true_action"], pred["action"]))
        prio_scores.append(accuracy_score(va["true_priority"], pred["priority"]))
    return {name: (float(np.mean(s)), float(np.std(s))) for name, s in
            [("category", cat_scores), ("action", act_scores), ("priority", prio_scores)]}


def run_evaluation(include_cv: bool = True) -> dict:
    """Train on the training split, then measure on test and challenge sets."""
    data = pd.read_csv(config.SYNTHETIC_CSV)
    challenge = pd.read_csv(config.CHALLENGE_CSV)
    train, test = data[data.split == "train"], data[data.split == "test"]
    model = SmartInboxModel().fit(train)
    results = {
        "dataset": {"train": len(train), "test": len(test), "challenge": len(challenge),
                    "seed": config.RANDOM_SEED},
        "test": evaluate_on(model, train, test),
        "challenge": evaluate_on(model, train, challenge),
    }
    if include_cv:
        results["cv"] = grouped_cv(train)
    return results


def summary_table(res: dict, task: str) -> pd.DataFrame:
    """One row per variant: accuracy and macro-F1 for a task (category/action/priority)."""
    rows = []
    for name, v in res["variants"].items():
        row = {"Variant": name, "Accuracy": v[task]["accuracy"], "Macro F1": v[task]["macro_f1"]}
        if task == "priority":
            row["High recall"] = v["high_recall"]
            row["High precision"] = v["high_precision"]
        rows.append(row)
    return pd.DataFrame(rows)


def _pct(x: float) -> str:
    return "n/a" if x != x else f"{x:.1%}"  # x != x is True only for NaN


def extra_sections(results: dict) -> list[str]:
    """Automation trade-off and typo robustness (see smartinbox/learning.py)."""
    from smartinbox import learning
    from smartinbox.classifier import train_default_model

    lines = ["## Automation vs human review (confidence threshold)", "",
             f"The app uses {config.CATEGORY_CONFIDENCE_THRESHOLD:.2f}. Other values are what-ifs, shown on "
             "the app's KPIs & Insights page.", "",
             "| Set | Confidence needed | Handled automatically | Correct when automatic | "
             "Unchecked mistakes per 100 |", "|---|---|---|---|---|"]
    for set_name in ["test", "challenge"]:
        curve = learning.automation_curve(results[set_name]["predictions"], [0.3, 0.4, 0.5, 0.6])
        for row in curve.itertuples():
            lines.append(f"| {set_name.title()} | {row.threshold:.2f} | {_pct(row.automation_rate)} | "
                         f"{_pct(row.auto_accuracy)} | {row.unchecked_errors_per_100:.1f} |")
    lines += ["", "## Robustness to typos", "",
              "Random typos (letters swapped, dropped or doubled) added to a share of the words.", ""]
    model = train_default_model()
    data = pd.read_csv(config.SYNTHETIC_CSV)
    for set_name, emails in [("Test", data[data["split"] == "test"]),
                             ("Challenge", pd.read_csv(config.CHALLENGE_CSV))]:
        table = learning.typo_stress_test(model, emails)
        lines.append(f"**{set_name} set**")
        lines.append("")
        lines.append("| " + " | ".join(table.columns) + " |")
        lines.append("|" + "---|" * len(table.columns))
        for _, row in table.iterrows():
            lines.append("| " + " | ".join([row.iloc[0]] + [_pct(v) for v in row.values[1:]]) + " |")
        lines.append("")
    lines += ["How to read this: a figure that rises with more typos is not a real gain. Accuracy moves up "
              "and down by a few emails between typo levels, so the honest reading is 'no real loss'. "
              "The steady signal is the Review Queue share, which grows as emails get messier.", ""]
    return lines


def write_markdown(results: dict) -> str:
    """Write docs/model_results.md and return its text."""
    lines = [
        "# SmartInbox – Model check results",
        "",
        f"Generated by `python -m smartinbox.evaluate` on {date.today().isoformat()}.  ",
        f"Data: {results['dataset']['train']} training emails, {results['dataset']['test']} test emails "
        f"(templates never seen in training), {results['dataset']['challenge']} hand-written challenge "
        f"emails. Random seed {results['dataset']['seed']}.",
        "",
        "> **Read this first.** These are MEASURED results on SYNTHETIC data. The labels come from our own "
        "generator and rubric, and the same author wrote the templates, the rules and the challenge set, "
        "so even the test and challenge figures are likely optimistic. They show the model working as "
        "designed; they are not evidence of accuracy on a real inbox.",
        "",
    ]
    for set_name in ["test", "challenge"]:
        r = results[set_name]
        lines.append(f"## {set_name.title()} set")
        lines.append("")
        for task in ["category", "action", "priority"]:
            lines.append(f"**{task.title()}**")
            lines.append("")
            tbl = summary_table(r, task)
            lines.append("| " + " | ".join(tbl.columns) + " |")
            lines.append("|" + "---|" * len(tbl.columns))
            for _, row in tbl.iterrows():
                cells = [row["Variant"]] + [_pct(v) for v in row.values[1:]]
                lines.append("| " + " | ".join(cells) + " |")
            lines.append("")
        lines.append(f"Hybrid: {_pct(r['review_rate'])} of emails sent to the Review Queue. "
                     f"Category and action both correct on {_pct(r['auto_accepted_accuracy'])} of the "
                     f"auto-accepted emails and {_pct(r['review_queue_accuracy'])} of the reviewed ones.")
        lines.append("")
    if "cv" in results:
        lines.append("## Grouped 5-fold cross-validation (training split, hybrid)")
        lines.append("")
        for task, (mean, std) in results["cv"].items():
            lines.append(f"* {task.title()} accuracy: {mean:.1%} ± {std:.1%}")
        lines.append("")
    lines += extra_sections(results)
    text = "\n".join(lines)
    config.DOCS_DIR.mkdir(exist_ok=True)
    (config.DOCS_DIR / "model_results.md").write_text(text, encoding="utf-8")
    return text


if __name__ == "__main__":
    print(write_markdown(run_evaluation()))
