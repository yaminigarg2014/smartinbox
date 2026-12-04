"""The visual theme: brand colours in the config, safe headline HTML, dark chart styling."""

import re
import tomllib

import plotly.graph_objects as go

from smartinbox import config, theme


def test_config_uses_the_brand_palette():
    cfg = tomllib.loads((config.PROJECT_ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))["theme"]
    assert cfg["base"] == "dark"
    assert cfg["backgroundColor"] == theme.FOREST == "#06110C"
    assert cfg["secondaryBackgroundColor"] == theme.CHARCOAL == "#171717"
    assert cfg["primaryColor"] == theme.CRIMSON == "#A31C1B"
    assert cfg["textColor"] == theme.OFF_WHITE == "#F5F5F5"
    assert cfg["baseFontSize"] == 15


def test_page_title_keeps_words_and_escapes_html(monkeypatch):
    shown = []
    monkeypatch.setattr(theme.st, "markdown", lambda text, **kw: shown.append(text))
    theme.page_title("KPIs & Insights", "KPIs", "& Insights <b>")
    html = shown[0]
    assert "05 / 06" in html and "KPIs &amp; Insights" in html
    assert html.count("<svg") == 1  # the page's own line icon, not an emoji
    assert '<span class="si-accent">KPIs</span>' in html
    assert "&amp; Insights &lt;b&gt;" in html and "<b>" not in html


def test_style_figure_is_transparent_and_readable():
    fig = theme.style_figure(go.Figure(go.Bar(x=[1, 2], y=["a", "b"])), height=300)
    assert fig.layout.paper_bgcolor == "rgba(0,0,0,0)" and fig.layout.plot_bgcolor == "rgba(0,0,0,0)"
    assert fig.layout.height == 300
    assert fig.layout.font.color == theme.SAGE


def test_every_page_has_its_own_icon_and_no_emoji_icons():
    assert set(theme.ICONS) == set(theme.PAGES)
    for page in theme.PAGES:
        svg = theme.icon_svg(page)
        assert svg.startswith("<svg") and 'viewBox="0 0 24 24"' in svg
    assert theme.icon_svg("Unknown page") == ""
    app = (config.PROJECT_ROOT / "app.py").read_text(encoding="utf-8")
    assert not re.search(r"st\.Page\([^)]*icon=", app)  # menu icons come from theme.ICONS
    assert theme.FAVICON.exists()
