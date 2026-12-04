"""Visual theme: editorial, dark "luxury" look (forest green, charcoal, crimson).

Colours and fonts are also set in .streamlit/config.toml (Streamlit's own theme).
This module adds what the theme settings cannot do: headline typography,
pill-shaped ghost buttons with arrows, hairline dividers, moody background
lighting, and one shared style for every Plotly chart.

Only looks change here; no text or behaviour.
"""

from __future__ import annotations

import html
from pathlib import Path
from urllib.parse import quote

import streamlit as st

FOREST = "#06110C"  # main background
CHARCOAL = "#171717"  # cards, navigation, overlays
CRIMSON = "#A31C1B"  # brand accent: headline accents, active states, CTA borders, glow
OFF_WHITE = "#F5F5F5"  # main text
SAGE = "#A0A8A4"  # muted text
HAIRLINE = "rgba(245, 245, 245, 0.10)"

# Chart colours, checked with a colour-blindness/contrast validator on the forest background.
CHART_CRIMSON = "#D6403D"  # brighter step of the brand crimson: #A31C1B is too dark for marks (2.5:1)
TIMELINE_COLORS = {"Overdue": "#D6403D", "Due today": "#C8922A", "Upcoming": "#2A9A86"}
SEQUENTIAL = ["#723736", "#A33634", "#CC4744", "#E67571", "#F4AEAB", "#FBE0DE"]  # few -> many

FAVICON = Path(__file__).resolve().parent.parent / "assets" / "smartinbox_icon.png"  # the envelope mark

PAGES = ["Model Demo", "Inbox", "Review Queue", "Timeline", "KPIs & Insights", "Gmail & Calendar"]

# Custom line icons drawn for SmartInbox (24 x 24 grid, 1.5 px strokes, round ends), used instead of
# emojis in the menu, the page headlines and the browser tab. Each value is the inside of an <svg>.
ICONS = {
    # an envelope with a small spark: the SmartInbox mark
    "Model Demo": '<rect x="2.75" y="7.25" width="16" height="12.5" rx="1.75"/>'
                  '<path d="M3.5 8.25l7.25 5.5 7.25-5.5"/><path d="M20.25 1.75v5M17.75 4.25h5"/>',
    # an inbox tray
    "Inbox": '<path d="M3 13.5l2.55-6.9A1.75 1.75 0 0 1 7.2 5.5h9.6a1.75 1.75 0 0 1 1.65 1.1L21 13.5v4.25'
             'A1.75 1.75 0 0 1 19.25 19.5H4.75A1.75 1.75 0 0 1 3 17.75z"/><path d="M3 13.5h5.25l1.5 2.5h4.5l1.5-2.5H21"/>',
    # a magnifying glass with a tick: a person checks the model
    "Review Queue": '<circle cx="10.5" cy="10.5" r="6.75"/><path d="M15.5 15.5L21 21"/>'
                    '<path d="M7.6 10.7l2 2 3.8-4"/>',
    # a line of deadlines with a dashed "now" marker
    "Timeline": '<path d="M2.5 13h1.75M7.75 13h1.5M14.75 13h1.5M19.75 13h1.75"/><circle cx="6" cy="13" r="1.75"/>'
                '<circle cx="12" cy="13" r="2.75"/><circle cx="18" cy="13" r="1.75"/><path d="M12 3v2.5M12 7.5v2"/>',
    # bars with a rising trend arrow
    "KPIs & Insights": '<path d="M3 20.5h18"/><path d="M6 20.5v-4.5M11 20.5v-7M16 20.5v-5"/>'
                       '<path d="M4 11.5l5-4.5 3.5 2.5L20 3.5"/><path d="M16 3.5h4v4"/>',
    # a calendar with an envelope inside
    "Gmail & Calendar": '<rect x="3" y="4.5" width="18" height="16" rx="2"/><path d="M3 9h18M8 2.5v4M16 2.5v4"/>'
                        '<rect x="7.25" y="12" width="9.5" height="6" rx="0.75"/><path d="M7.75 12.5l4.25 3 4.25-3"/>',
}


def icon_svg(page: str, size: int = 16, color: str = "currentColor") -> str:
    """The page's custom icon as inline SVG (empty string for an unknown page)."""
    body = ICONS.get(page)
    if not body:
        return ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
            f'fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" '
            f'aria-hidden="true">{body}</svg>')


def _icon_url(page: str) -> str:
    return "url(\"data:image/svg+xml," + quote(icon_svg(page, 24, "black")) + "\")"


def _nav_icon_css() -> str:
    """Menu icons: each page's SVG used as a mask, so it takes the link's text colour."""
    rules = [f'[data-testid="stSidebarNavLink"]:has(span[label="{page}"])::before {{ '
             f'-webkit-mask-image: {_icon_url(page)}; mask-image: {_icon_url(page)}; }}' for page in PAGES]
    return "<style>\n" + "\n".join(rules) + "\n</style>"

CSS = """
<style>
:root {
  --si-forest: #06110C; --si-charcoal: #171717; --si-crimson: #A31C1B;
  --si-text: #F5F5F5; --si-sage: #A0A8A4; --si-hair: rgba(245,245,245,0.10);
  --si-serif: 'Playfair Display', 'Didot', Georgia, serif;
  --si-sans: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif;
  /* ONE type scale for the whole app (1rem = 15px, set by baseFontSize in config.toml).
     caps  = small wide-tracked capitals: navigation, eyebrows, tabs, buttons, card and table labels
     small = captions, sidebar text, table cells      base = body text
     h4 1.125rem · h3 1.375rem · h2 1.75rem · page headline 3.25rem (also in config.toml) */
  --fs-caps: 0.75rem; --fs-small: 0.875rem; --fs-base: 1rem;
  --fs-h3: 1.375rem; --fs-h2: 1.75rem; --fs-hero: 3.25rem;
  --track-caps: 0.18em;
}

/* ---------- canvas: deep forest green with moody crimson light ---------- */
.stApp {
  background:
    radial-gradient(1100px 620px at 96% -12%, rgba(163,28,27,0.26), transparent 62%),
    radial-gradient(700px 520px at 70% 8%, rgba(163,28,27,0.07), transparent 70%),
    radial-gradient(900px 600px at -12% 112%, rgba(42,154,134,0.10), transparent 62%),
    linear-gradient(180deg, #06110C 0%, #040C08 100%);
  background-attachment: fixed;
}
.stApp::after {  /* the small sparkle from the reference, purely decorative */
  content: "\\2726"; position: fixed; right: 26px; bottom: 18px; font-size: 26px;
  color: rgba(160,168,164,0.28); pointer-events: none; z-index: 0;
}
::selection { background: rgba(163,28,27,0.55); color: #fff; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMainBlockContainer"] { padding-top: 3.2rem; max-width: 1320px; }
hr { border-color: var(--si-hair) !important; }

/* ---------- navigation (sidebar) ---------- */
[data-testid="stSidebar"] { background: rgba(23,23,23,0.94); border-right: 1px solid var(--si-hair); }
[data-testid="stSidebarNavLink"] { border-radius: 0; padding: 0.55rem 0.9rem; background: transparent !important; }
[data-testid="stSidebarNavLink"] span {
  font-family: var(--si-sans); text-transform: uppercase; letter-spacing: 0.22em;
  font-size: 0.72rem; font-weight: 500; color: var(--si-sage);
}
[data-testid="stSidebarNavLink"]:hover span { color: var(--si-text); }
[data-testid="stSidebarNavLink"]::before {  /* custom page icon (mask set per page in _nav_icon_css) */
  content: ""; flex: 0 0 16px; width: 16px; height: 16px; margin-right: 0.85rem; background-color: var(--si-sage);
  -webkit-mask-repeat: no-repeat; mask-repeat: no-repeat; -webkit-mask-size: contain; mask-size: contain;
  transition: background-color 0.2s ease; }
[data-testid="stSidebarNavLink"]:hover::before { background-color: var(--si-text); }
[data-testid="stSidebarNavLink"][aria-current="page"]::before { background-color: #E0605D; }
[data-testid="stSidebarNavLink"][aria-current="page"] {
  background: linear-gradient(90deg, rgba(163,28,27,0.20), transparent 85%) !important;
  box-shadow: inset 1px 0 0 var(--si-crimson);
}
[data-testid="stSidebarNavLink"][aria-current="page"] span { color: var(--si-text); }
[data-testid="stSidebarNavLink"][aria-current="page"]::after {
  content: ""; width: 5px; height: 5px; border-radius: 50%; margin-left: auto;
  background: var(--si-crimson); box-shadow: 0 0 10px 2px rgba(163,28,27,0.8);
}
[data-testid="stSidebarNavSeparator"] { border-color: var(--si-hair); }

[data-testid="stSidebarUserContent"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebarUserContent"] [data-testid="stCaptionContainer"] p,
[data-testid="stSidebarUserContent"] [role="radiogroup"] p { font-size: var(--fs-small) !important; line-height: 1.6; }
[data-testid="stSidebarUserContent"] [data-testid="stWidgetLabel"] p,
[data-testid="stSidebarUserContent"] [data-testid="stWidgetLabel"] [data-testid="stMarkdownContainer"] p {
  text-transform: uppercase; letter-spacing: var(--track-caps); font-size: var(--fs-caps) !important;
  color: var(--si-sage); font-weight: 500;
}
[data-testid="stSidebarUserContent"] [data-testid="stWidgetLabel"] p strong { font-weight: 600; color: var(--si-text); }

/* ---------- typography ---------- */
html, body, .stApp, p, li, label, input, textarea { font-family: var(--si-sans); }
.stMarkdown p, .stMarkdown li { font-size: var(--fs-base); letter-spacing: 0.005em; line-height: 1.7; }
h1, h2, h3, h4 { font-family: var(--si-serif) !important; color: var(--si-text); letter-spacing: -0.005em; }
h2 { font-weight: 600 !important; }
h3 { font-weight: 600 !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: var(--si-sage) !important;
  font-size: var(--fs-small) !important; letter-spacing: 0.01em; line-height: 1.6; }
code { font-size: 0.86em !important; color: var(--si-text) !important; background: rgba(245,245,245,0.07) !important;
  border-radius: 4px; padding: 0.1em 0.35em !important; }

.si-eyebrow { font-family: var(--si-sans); text-transform: uppercase; letter-spacing: 0.3em;
  font-size: var(--fs-caps); font-weight: 500; line-height: 1.9; margin-bottom: 0.7rem; }
.si-eyebrow .si-count { color: var(--si-sage); display: inline-flex; align-items: center; gap: 0.85rem; }
.si-eyebrow .si-count svg { color: #E0605D; filter: drop-shadow(0 0 6px rgba(163,28,27,0.6)); }
.si-eyebrow .si-name { color: var(--si-text); display: block; }
h1.si-hero { font-family: var(--si-serif) !important; font-weight: 800 !important;
  font-size: clamp(2.25rem, 3.6vw, var(--fs-hero)) !important; line-height: 1.04 !important;
  letter-spacing: -0.012em; text-transform: uppercase; padding: 0 !important; margin: 0 !important; }
h1.si-hero .si-accent { color: var(--si-crimson); text-shadow: 0 0 38px rgba(163,28,27,0.45); display: block; }
h1.si-hero .si-rest { color: var(--si-text); display: block; }
h1.si-hero .si-rest.si-long { font-size: var(--fs-h3); letter-spacing: 0.08em; line-height: 1.35; margin-top: 0.7rem;
  font-weight: 600; }
h1.si-hero [data-testid="stHeaderActionElements"] { display: none; }
.si-rule { width: 64px; height: 1px; background: rgba(245,245,245,0.38); margin: 1.5rem 0 1.4rem; }

/* ---------- buttons: pill-shaped ghost buttons with an arrow ---------- */
button[data-testid^="stBaseButton-secondary"], button[data-testid^="stBaseButton-primary"],
[data-testid="stDownloadButton"] button, [data-testid="stFormSubmitButton"] button {
  border-radius: 999px !important; background: transparent !important;
  border: 1px solid rgba(245,245,245,0.26) !important; color: var(--si-text) !important;
  padding: 0.62rem 1.35rem !important; transition: all 0.25s ease;
}
button[data-testid^="stBaseButton-secondary"] p, button[data-testid^="stBaseButton-primary"] p,
[data-testid="stDownloadButton"] button p, [data-testid="stFormSubmitButton"] button p {
  text-transform: uppercase; letter-spacing: var(--track-caps); font-size: var(--fs-caps) !important; font-weight: 500;
}
button[data-testid^="stBaseButton-secondary"]::after, button[data-testid^="stBaseButton-primary"]::after,
[data-testid="stDownloadButton"] button::after, [data-testid="stFormSubmitButton"] button::after {
  content: "\\2192"; margin-left: 0.9rem; font-size: var(--fs-base); transition: transform 0.25s ease;
}
button[data-testid^="stBaseButton-primary"], [data-testid="stFormSubmitButton"] button[kind^="primary"] {
  border-color: var(--si-crimson) !important;
  background: linear-gradient(180deg, rgba(163,28,27,0.20), rgba(163,28,27,0.06)) !important;
}
button[data-testid^="stBaseButton-secondary"]:hover, button[data-testid^="stBaseButton-primary"]:hover,
[data-testid="stDownloadButton"] button:hover, [data-testid="stFormSubmitButton"] button:hover {
  border-color: var(--si-crimson) !important; background: rgba(163,28,27,0.12) !important;
  box-shadow: 0 0 0 1px rgba(163,28,27,0.35), 0 10px 34px -10px rgba(163,28,27,0.75);
}
button[data-testid^="stBaseButton"]:hover::after,
[data-testid="stDownloadButton"] button:hover::after, [data-testid="stFormSubmitButton"] button:hover::after {
  transform: translateX(4px);
}
button[data-testid^="stBaseButton"]:disabled { opacity: 0.38; box-shadow: none !important; }
button[data-testid^="stBaseButton"]:focus-visible { outline: 1px solid #E67571; outline-offset: 3px; }

/* ---------- tabs ---------- */
[data-testid="stTabs"] [role="tablist"] { gap: 2.4rem; }
[data-testid="stTab"] { background: transparent !important; }
[data-testid="stTab"] p { text-transform: uppercase; letter-spacing: var(--track-caps); font-size: var(--fs-caps) !important;
  font-weight: 500; color: var(--si-sage) !important; transition: color 0.2s ease; }
[data-testid="stTab"]:hover p, [data-testid="stTab"][aria-selected="true"] p { color: var(--si-text) !important; }
[data-testid="stTabs"] .react-aria-SelectionIndicator { background: var(--si-crimson) !important;
  box-shadow: 0 0 12px rgba(163,28,27,0.9); }
/* older Streamlit versions */
[data-baseweb="tab-highlight"] { background: var(--si-crimson) !important; }

/* ---------- cards: metrics, forms, expanders, alerts ---------- */
[data-testid="stMetric"] {
  background: linear-gradient(180deg, rgba(23,23,23,0.88), rgba(23,23,23,0.55));
  border: 1px solid var(--si-hair); border-radius: 6px; padding: 1.05rem 1.2rem;
}
[data-testid="stMetricLabel"] p { text-transform: uppercase; letter-spacing: var(--track-caps); font-size: var(--fs-caps) !important;
  color: var(--si-sage); font-weight: 500; }
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] *,
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {  /* wrap long values instead of cutting them off */
  white-space: normal !important; overflow: visible !important; text-overflow: clip !important; }
[data-testid="stMetricValue"] { font-weight: 600; font-size: var(--fs-h2) !important;
  line-height: 1.15; }
[data-testid="stForm"] { border: 1px solid var(--si-hair) !important; background: rgba(23,23,23,0.40); border-radius: 8px; }
[data-testid="stExpander"] details { border: 1px solid var(--si-hair) !important; border-radius: 6px;
  background: rgba(23,23,23,0.45); }
[data-testid="stExpander"] summary p { font-size: var(--fs-base); letter-spacing: 0.02em; font-weight: 500; }
[data-testid="stMetricDelta"] div { font-size: var(--fs-small) !important; }
[data-testid="stMetricDelta"], [data-testid="stMetricDelta"] * { white-space: normal !important;
  overflow: visible !important; text-overflow: clip !important; }
[data-testid="stAlertContainer"] p { font-size: var(--fs-base); }
[data-testid="stAlertContainer"] { border-radius: 6px; border: 1px solid var(--si-hair); }
[data-testid="stAlertContentInfo"] { color: var(--si-text); }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) {
  background: linear-gradient(90deg, rgba(23,23,23,0.92), rgba(23,23,23,0.6)) !important;
  border-left: 2px solid var(--si-sage); }

/* ---------- tables ---------- */
[data-testid="stTable"] table { border-collapse: collapse; background: rgba(23,23,23,0.45); }
[data-testid="stTable"] th { text-transform: uppercase; letter-spacing: 0.14em; font-size: var(--fs-caps);
  color: var(--si-sage) !important; font-weight: 500; background: var(--si-charcoal) !important;
  border-color: var(--si-hair) !important; }
[data-testid="stTable"] td { border-color: var(--si-hair) !important; font-size: var(--fs-small); line-height: 1.5; }
[data-testid="stTable"] tbody th { color: var(--si-text) !important; text-transform: none; letter-spacing: 0.01em;
  font-size: var(--fs-small); font-weight: 600; background: transparent !important; }
[data-testid="stDataFrame"] { border: 1px solid var(--si-hair); border-radius: 6px; }

/* ---------- inputs ---------- */
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="textarea"] { border-radius: 6px !important; }
[data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:focus-within, [data-baseweb="textarea"]:focus-within {
  border-color: var(--si-crimson) !important; box-shadow: 0 0 0 1px rgba(163,28,27,0.4);
}
</style>
"""


def inject() -> None:
    """Add the custom styling to the page (called once per run from app.py)."""
    st.html(CSS)
    st.html(_nav_icon_css())


def page_title(page: str, accent: str, rest: str = "") -> None:
    """Editorial page headline: a wide-tracked eyebrow, a crimson accent line and an off-white line.

    The words are the page's existing title, only styled differently.
    """
    number = PAGES.index(page) + 1 if page in PAGES else 0
    count = f"{number:02d} / {len(PAGES):02d}" if number else ""
    st.markdown(
        f'<div class="si-eyebrow"><span class="si-count">{icon_svg(page, 18)}{count}</span>'
        f'<span class="si-name">{html.escape(page)}</span></div>'
        f'<h1 class="si-hero"><span class="si-accent">{html.escape(accent)}</span>'
        f'<span class="si-rest{" si-long" if len(rest) > 14 else ""}">{html.escape(rest)}</span></h1>'
        f'<div class="si-rule"></div>',
        unsafe_allow_html=True)


def style_figure(fig, height: int | None = None):
    """Dark, minimal Plotly styling to match the theme (transparent, hairline grid, theme fonts)."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, Inter, sans-serif", color=SAGE, size=12),
        title_font=dict(family="Playfair Display, Georgia, serif", color=OFF_WHITE, size=17),
        title_x=0, title_xanchor="left",
        legend=dict(font=dict(color=OFF_WHITE, size=12), bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor=CHARCOAL, bordercolor="#333333", font=dict(color=OFF_WHITE)),
    )
    fig.update_xaxes(automargin=True, gridcolor="rgba(245,245,245,0.07)", linecolor="rgba(245,245,245,0.18)",
                     zerolinecolor="rgba(245,245,245,0.12)", tickfont=dict(color=SAGE))
    fig.update_yaxes(automargin=True, gridcolor="rgba(245,245,245,0.07)", linecolor="rgba(245,245,245,0.18)",
                     zerolinecolor="rgba(245,245,245,0.12)", tickfont=dict(color=OFF_WHITE))
    if height:
        fig.update_layout(height=height)
    return fig
