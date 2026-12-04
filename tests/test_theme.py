"""The visual theme: light palette in the config, safe headline HTML, chart styling, process maps."""

import re
import tomllib

import plotly.graph_objects as go

from smartinbox import business_case as bc
from smartinbox import config, theme


def test_config_uses_the_light_professional_palette():
    cfg = tomllib.loads((config.PROJECT_ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))["theme"]
    assert cfg["base"] == "light"
    assert cfg["backgroundColor"] == theme.WHITE == "#FFFFFF"
    assert cfg["primaryColor"] == theme.FOREST == "#145C47"
    assert cfg["textColor"] == theme.INK == "#17211C"
    assert cfg["baseFontSize"] >= 16  # larger, easier-to-read text everywhere


def test_page_title_shows_step_and_escapes_html(monkeypatch):
    shown = []
    monkeypatch.setattr(theme.st, "markdown", lambda text, **kw: shown.append(text))
    theme.page_title("KPIs & Insights", "KPIs & Insights", "Targets <b>")
    html = shown[0]
    assert f"06 / {len(theme.PAGES):02d}" in html and "KPIs &amp; Insights" in html
    assert html.count("<svg") == 1  # the page's own line icon, not an emoji
    assert '<h1 class="si-hero">KPIs &amp; Insights</h1>' in html
    assert "Targets &lt;b&gt;" in html and "<b>" not in html


def test_style_figure_is_transparent_and_readable():
    fig = theme.style_figure(go.Figure(go.Bar(x=[1, 2], y=["a", "b"])), height=300)
    assert fig.layout.paper_bgcolor == "rgba(0,0,0,0)" and fig.layout.plot_bgcolor == "rgba(0,0,0,0)"
    assert fig.layout.height == 300
    assert fig.layout.font.color == theme.MUTED and fig.layout.font.size >= 14


def test_every_page_has_its_own_icon_and_no_emoji_icons():
    assert set(theme.ICONS) == set(theme.PAGES)
    for page in theme.PAGES:
        svg = theme.icon_svg(page)
        assert svg.startswith("<svg") and 'viewBox="0 0 24 24"' in svg
    assert theme.icon_svg("Unknown page") == ""
    app = (config.PROJECT_ROOT / "app.py").read_text(encoding="utf-8")
    assert not re.search(r"st\.Page\([^)]*icon=", app)  # menu icons come from theme.ICONS
    titles = re.findall(r'st\.Page\([^)]*title="([^"]+)"', app)
    assert titles == theme.PAGES  # the menu order matches the step numbers on each page
    assert theme.FAVICON.exists()


def test_process_maps_draw_every_step_and_edge():
    for lanes, steps, edges in [(bc.AS_IS_LANES, bc.AS_IS_STEPS, bc.AS_IS_EDGES),
                                (bc.TO_BE_LANES, bc.TO_BE_STEPS, bc.TO_BE_EDGES)]:
        ids = {s["id"] for s in steps}
        assert all(e[0] in ids and e[1] in ids for e in edges)
        assert all(0 <= s["lane"] < len(lanes) for s in steps)
        svg = theme.process_map_svg(lanes, steps, edges)
        assert svg.count("<rect") >= len(steps) and svg.count("marker-end") == len(edges)
        for s in steps:
            assert s["title"].split()[0] in svg
    as_is = theme.process_map_svg(bc.AS_IS_LANES, bc.AS_IS_STEPS, bc.AS_IS_EDGES)
    to_be = theme.process_map_svg(bc.TO_BE_LANES, bc.TO_BE_STEPS, bc.TO_BE_EDGES)
    marker = re.compile(r'marker id="([^"]+)"')
    assert marker.search(as_is).group(1) != marker.search(to_be).group(1)  # each map draws its own arrowheads


def test_no_en_or_em_dashes_in_what_users_read():
    files = [config.PROJECT_ROOT / "app.py", *sorted((config.PROJECT_ROOT / "views").glob("*.py")),
             *sorted((config.PROJECT_ROOT / "smartinbox").glob("*.py"))]
    for f in files:
        text = f.read_text(encoding="utf-8")
        assert "–" not in text and "—" not in text, f.name
