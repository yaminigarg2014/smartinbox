"""The business case content: consistent, honest, and linked to the brief."""

import re

from streamlit.testing.v1 import AppTest

from smartinbox import business_case as bc
from smartinbox import config, kpis


def test_alternative_scores_use_every_criterion_and_weights_sum_to_one():
    assert abs(sum(bc.CRITERIA.values()) - 1) < 1e-9
    for alt in bc.ALTERNATIVES:
        assert len(alt["Scores"]) == len(bc.CRITERIA)
        assert all(1 <= s <= 5 for s in alt["Scores"])
    ranked = bc.weighted_scores()
    assert [r["Score"] for r in ranked] == sorted((r["Score"] for r in ranked), reverse=True)
    assert "chosen" in ranked[0]["Type"]
    # the choice is not an artefact of the weights: equal weights give the same winner
    assert max(bc.ALTERNATIVES, key=lambda a: sum(a["Scores"]))["Option"] == ranked[0]["Option"]


def test_alternatives_go_beyond_automation():
    types = {a["Type"] for a in bc.ALTERNATIVES}
    assert "Process redesign" in types and "No change" in types


def test_every_pain_point_is_drawn_tracked_and_fixed():
    codes = [p["#"] for p in bc.PAIN_POINTS]
    assert codes == [f"P{i}" for i in range(1, len(codes) + 1)]
    drawn = {s["pain"] for s in bc.AS_IS_STEPS if s.get("pain")}
    fixed = {c for s in bc.TO_BE_STEPS for c in s.get("fix", "").split()}
    assert drawn == set(codes) == fixed  # every AS-IS pain point has a TO-BE step that removes it
    assert all(p["KPI that tracks it"] for p in bc.PAIN_POINTS)


def test_stakeholders_are_hypotheses_until_validated():
    assert "hypothes" in bc.STAKEHOLDER_NOTE.lower()
    assert (config.PROJECT_ROOT / "docs" / "stakeholder_engagement.md").exists()
    for s in bc.STAKEHOLDERS:
        assert 1 <= s["Influence"] <= 5 and 1 <= s["Interest"] <= 5


def test_targets_quoted_on_the_page_match_the_kpi_targets():
    """The business case may quote targets, but they must be the same as the KPI table's."""
    text = " ".join(p["KPI that tracks it"] for p in bc.PAIN_POINTS) + " ".join(b["text"] for b in bc.BENEFITS)
    shares = {round(v * 100) for v in kpis.TARGETS.values() if v <= 1}
    quoted = re.findall(r"target (\d+)%", text)
    assert quoted and all(int(q) in shares for q in quoted), quoted


def test_brief_map_covers_all_ten_criteria_and_docs_exist():
    assert [b[0].split(".")[0] for b in bc.BRIEF_MAP] == [str(i) for i in range(1, 11)]
    for doc in ("brief_compliance.md", "decision_record.md", "stakeholder_engagement.md"):
        assert (config.PROJECT_ROOT / "docs" / doc).exists(), doc


def test_transformation_page_runs_and_shows_both_process_maps():
    at = AppTest.from_file(str(config.PROJECT_ROOT / "views" / "transformation.py"), default_timeout=120).run()
    assert not at.exception, at.exception[0].value if at.exception else ""
    html = " ".join(m.value for m in at.markdown)
    assert html.count('<div class="si-map"') == 2
    assert [t.label for t in at.tabs][:3] == ["1. Landscape", "2. Stakeholders", "3. AS-IS"]
