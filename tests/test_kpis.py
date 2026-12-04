"""KPIs: targets and measured results are never mixed up."""

import pandas as pd

from smartinbox import kpis


def test_time_saved_arithmetic():
    est = kpis.time_saved(0.8, kpis.TimeAssumptions(emails_per_day=100, manual_minutes=1.0,
                                                    auto_minutes=0.25, review_minutes=1.0))
    assert est["before"] == 100
    assert abs(est["after"] - (100 * (0.8 * 0.25 + 0.2 * 1.0))) < 1e-9
    assert abs(est["share"] - 0.6) < 1e-9


def test_pending_visibility_counts_only_emails_needing_a_response():
    inbox = pd.DataFrame({"action": ["Reply required", "Follow-up required", "No action"],
                          "due_at": [pd.Timestamp("2026-12-04"), pd.NaT, pd.NaT],
                          "status": ["Open", "Open", "Open"]})
    share, n = kpis.pending_visibility(inbox)
    assert n == 2 and share == 0.5


def test_status_labels_are_honest():
    assert kpis._status([0.9, 0.9], 0.8) == "✓ Met on both sets"
    assert kpis._status([0.9, 0.7], 0.8) == "△ Met on test set only"
    assert kpis._status([0.5, 0.6], 0.8) == "✕ Below target"
    assert kpis._status([float("nan")], 0.8) == "Not measured"


def test_kpi_table_separates_targets_measured_and_estimates(model):
    from smartinbox import config, database, evaluate, services
    results = evaluate.run_evaluation(include_cv=False)
    conn = database.connect()
    services.load_synthetic(conn, model)
    inbox = database.load_inbox(conn, "synthetic")
    table = kpis.kpi_table(results, inbox, 0.5).set_index("KPI")
    assert table.loc["Triage time saved", "Status"].startswith("◇ Estimate only")
    assert table.loc["User satisfaction", "Status"].startswith("○ Not measured")
    assert table.loc["High-priority recall", "Measured: test set"] == "100.0%"
    assert table.loc["Pending-response visibility", "Status"] == "✓ Met"
    assert all(t.startswith(("≥", "100%", "All")) for t in table["Proposed target"])
