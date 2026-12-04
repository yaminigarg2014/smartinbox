"""Business KPIs: proposed targets next to measured results, kept strictly apart.

The project brief asks for measurable outcomes and says: "Do not invent results.
Clearly distinguish proposed targets from actual measured results." So every KPI
row here has three clearly different kinds of number:

* PROPOSED TARGET - our assumption of what "good enough" means (set below).
* MEASURED        - computed by running the model on the synthetic test and
                    challenge sets, or counted in the inbox. Real numbers, but
                    on synthetic data.
* ESTIMATE / NOT MEASURED - time saved is an estimate from assumptions you can
                    change; user satisfaction needs a user study and is not measured.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from smartinbox import config

HYBRID = "Hybrid (used by the app)"

# PROPOSED TARGETS (assumptions, not results). Shares are 0-1.
TARGETS = {
    "category_accuracy": 0.80,
    "action_accuracy": 0.85,
    "priority_accuracy": 0.85,
    "high_recall": 0.95,  # missing an urgent email is the costly mistake
    "high_precision": 0.75,
    "automation_rate": 0.70,  # share of emails labelled without a person checking
    "pending_visibility": 1.00,  # every email that needs a response has a deadline
    "time_saved": 0.40,
    "satisfaction": 4.0,  # out of 5
}

# Live Gmail/Calendar checklist (docs/LIVE_TEST_CHECKLIST.md) as REPORTED by the project owner.
LIVE_TEST = {"date": "4 Dec 2026", "passed": "1–6, 9–13, 15, 17", "not_run": "7, 8, 14, 16, 18–20"}


def pending_visibility(inbox: pd.DataFrame) -> tuple[float, int]:
    """Share of emails needing a response that have a reply-by deadline and a status."""
    needing = inbox[inbox["action"].isin(config.ACTIONS_NEEDING_RESPONSE)]
    if needing.empty:
        return float("nan"), 0
    visible = needing["due_at"].notna() & needing["status"].notna()
    return float(visible.mean()), len(needing)


@dataclass
class TimeAssumptions:
    """Minutes per email. These are ASSUMPTIONS for an estimate, not measurements."""
    emails_per_day: int = 80
    manual_minutes: float = 1.0  # read, decide importance and action, remember the deadline
    auto_minutes: float = 0.3  # glance at SmartInbox's label and deadline
    review_minutes: float = 1.0  # check and confirm/correct an uncertain email


def time_saved(automation_rate: float, a: TimeAssumptions) -> dict:
    """Estimated triage minutes per day before and after SmartInbox."""
    before = a.emails_per_day * a.manual_minutes
    after = a.emails_per_day * (automation_rate * a.auto_minutes + (1 - automation_rate) * a.review_minutes)
    saved = before - after
    return {"before": before, "after": after, "saved": saved,
            "share": saved / before if before else float("nan"),
            "hours_per_month": saved * 21 / 60}  # about 21 working days a month


def _status(values: list[float], target: float) -> str:
    vals = [v for v in values if v == v]
    if not vals:
        return "Not measured"
    met = [v >= target for v in vals]
    if all(met):
        return "✓ Met" if len(vals) == 1 else "✓ Met on both sets"
    if any(met):
        return "△ Met on test set only" if met[0] else "△ Met on challenge set only"
    return "✕ Below target"


def _pct(x: float) -> str:
    return "–" if x != x else f"{x:.1%}"


def kpi_table(results: dict, inbox: pd.DataFrame, saving_share: float) -> pd.DataFrame:
    """One row per KPI from the brief: target vs measured, with an honest status."""
    t, c = results["test"], results["challenge"]
    th, ch = t["variants"][HYBRID], c["variants"][HYBRID]
    visibility, n_needing = pending_visibility(inbox)
    rows = []

    def measured(name, why, key, test_val, chal_val):
        rows.append({"KPI": name, "Why it matters": why, "Proposed target": f"≥ {TARGETS[key]:.0%}",
                     "Measured: test set": _pct(test_val), "Measured: challenge set": _pct(chal_val),
                     "Status": _status([test_val, chal_val], TARGETS[key])})

    measured("Category accuracy", "Emails filed in the right place", "category_accuracy",
             th["category"]["accuracy"], ch["category"]["accuracy"])
    measured("Action accuracy", "Knowing what each email needs from you", "action_accuracy",
             th["action"]["accuracy"], ch["action"]["accuracy"])
    measured("Priority accuracy", "Attention goes to what matters", "priority_accuracy",
             th["priority"]["accuracy"], ch["priority"]["accuracy"])
    measured("High-priority recall", "Urgent emails are not missed", "high_recall",
             th["high_recall"], ch["high_recall"])
    measured("High-priority precision", "'High' is not over-used", "high_precision",
             th["high_precision"], ch["high_precision"])
    measured("Automation rate", "Emails handled without a person checking", "automation_rate",
             1 - t["review_rate"], 1 - c["review_rate"])
    rows.append({"KPI": "Pending-response visibility",
                 "Why it matters": "Every email needing a reply has a deadline and status",
                 "Proposed target": "100%", "Measured: test set": f"{_pct(visibility)} of {n_needing} emails",
                 "Measured: challenge set": "(counted in the inbox)",
                 "Status": _status([visibility], TARGETS["pending_visibility"])})
    rows.append({"KPI": "Triage time saved", "Why it matters": "Hours given back to the team",
                 "Proposed target": f"≥ {TARGETS['time_saved']:.0%}",
                 "Measured: test set": f"ESTIMATE {_pct(saving_share)}",
                 "Measured: challenge set": "from assumptions below",
                 "Status": "◇ Estimate only – not measured"})
    rows.append({"KPI": "User satisfaction", "Why it matters": "People actually adopt the new process",
                 "Proposed target": f"≥ {TARGETS['satisfaction']:.1f} / 5",
                 "Measured: test set": "–", "Measured: challenge set": "–",
                 "Status": "○ Not measured – needs a user study"})
    rows.append({"KPI": "Gmail & Calendar work on a real account",
                 "Why it matters": "The automation works outside the demo",
                 "Proposed target": "All 20 live checklist steps",
                 "Measured: test set": f"Steps {LIVE_TEST['passed']} passed",
                 "Measured: challenge set": f"Not yet run: {LIVE_TEST['not_run']}",
                 "Status": f"△ Partly verified ({LIVE_TEST['date']}, reported)"})
    return pd.DataFrame(rows)
