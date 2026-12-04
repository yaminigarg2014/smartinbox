"""Visual theme: a clean, professional light look (white canvas, forest-green accent, crimson brand mark).

Colours and fonts are also set in .streamlit/config.toml (Streamlit's own theme).
This module adds what the theme settings cannot do: page headlines, one type scale for every
element, card styling, the custom menu icons, the process-map drawings used on the
Transformation page, and one shared style for every Plotly chart.
"""

from __future__ import annotations

import html
import textwrap
from pathlib import Path
from urllib.parse import quote

import streamlit as st

WHITE = "#FFFFFF"  # main background and cards
CANVAS = "#F6F7F5"  # sidebar and soft panels
INK = "#17211C"  # main text (near-black with a green tint)
MUTED = "#56615B"  # secondary text, axis labels
BORDER = "#E2E6E3"  # hairlines and card borders
FOREST = "#145C47"  # primary accent: buttons, active tab, links
FOREST_SOFT = "#E8F1ED"  # tint for active menu item and "automated" steps
CRIMSON = "#A31C1B"  # brand mark and pain points

# Chart colours, checked with a colour-blindness and contrast validator on the white background.
CHART_PRIMARY = "#2A6FB0"  # single-series bars and the first line (blue, 4.9:1 on white)
CHART_SECOND = "#C8322F"  # the second line (red; blue and red stay apart for every colour-vision type)
TIMELINE_COLORS = {"Overdue": "#C42B3B", "Due today": "#B07400", "Upcoming": "#2A6FB0"}
SEQUENTIAL = ["#7FBFA2", "#5DA587", "#418A6C", "#2A6F53", "#18553F", "#0A3B2C"]  # few -> many (one hue)
STATUS_COLORS = {"✓": "#067647", "△": "#9A5B00", "✕": "#B42318"}  # met, partly, not met (text colours)

FAVICON = Path(__file__).resolve().parent.parent / "assets" / "smartinbox_icon.png"  # the envelope mark

PAGES = ["Transformation", "Model Demo", "Inbox", "Review Queue", "Timeline", "KPIs & Insights",
         "Gmail & Calendar"]

# Custom line icons drawn for SmartInbox (24 x 24 grid, 1.5 px strokes, round ends), used instead of
# emojis in the menu and the page headlines. Each value is the inside of an <svg>.
ICONS = {
    # two boxes joined by an arrow: from the AS-IS process to the TO-BE process
    "Transformation": '<rect x="2.75" y="7.5" width="6.5" height="9" rx="1.25"/>'
                      '<rect x="14.75" y="4.5" width="6.5" height="15" rx="1.25"/>'
                      '<path d="M10.5 12h3M11.75 10.25L13.5 12l-1.75 1.75"/>',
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
  --si-ink: #17211C; --si-muted: #56615B; --si-border: #E2E6E3; --si-canvas: #F6F7F5;
  --si-forest: #145C47; --si-forest-soft: #E8F1ED; --si-crimson: #A31C1B;
  --si-serif: 'Source Serif 4', Georgia, 'Times New Roman', serif;
  --si-sans: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
  /* ONE type scale for the whole app (1rem = 17px, set by baseFontSize in config.toml):
     label 15px · small 16px · body 17px · lead 19px · h3 23px · h2 30px · page title 44px */
  --fs-label: 0.875rem; --fs-small: 0.9375rem; --fs-base: 1rem; --fs-lead: 1.125rem;
  --fs-h3: 1.375rem; --fs-h2: 1.75rem; --fs-hero: 2.625rem;
  --si-radius: 12px; --si-shadow: 0 1px 2px rgba(23,33,28,0.05), 0 1px 3px rgba(23,33,28,0.04);
}

/* ---------- page canvas and layout ---------- */
.stApp { background: #FFFFFF; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMainBlockContainer"] { padding-top: 3.5rem; padding-bottom: 4rem; max-width: 1240px; }
hr { border-color: var(--si-border) !important; }
::selection { background: #CFE3DA; }

/* ---------- navigation (sidebar) ---------- */
[data-testid="stSidebar"] { background: var(--si-canvas); border-right: 1px solid var(--si-border); }
[data-testid="stSidebarNav"] { padding-top: 0.5rem; }
[data-testid="stSidebarNavLink"] { border-radius: 8px; padding: 0.55rem 0.8rem; margin: 1px 0; }
[data-testid="stSidebarNavLink"] span { font-family: var(--si-sans); font-size: var(--fs-base);
  font-weight: 500; color: var(--si-muted); letter-spacing: 0; }
[data-testid="stSidebarNavLink"]:hover { background: #ECEFED !important; }
[data-testid="stSidebarNavLink"]:hover span { color: var(--si-ink); }
[data-testid="stSidebarNavLink"]::before {  /* custom page icon (mask set per page in _nav_icon_css) */
  content: ""; flex: 0 0 18px; width: 18px; height: 18px; margin-right: 0.8rem; background-color: var(--si-muted);
  -webkit-mask-repeat: no-repeat; mask-repeat: no-repeat; -webkit-mask-size: contain; mask-size: contain; }
[data-testid="stSidebarNavLink"][aria-current="page"] { background: var(--si-forest-soft) !important; }
[data-testid="stSidebarNavLink"][aria-current="page"] span { color: var(--si-forest); font-weight: 600; }
[data-testid="stSidebarNavLink"][aria-current="page"]::before { background-color: var(--si-forest); }
[data-testid="stSidebarNavSeparator"] { border-color: var(--si-border); }
[data-testid="stSidebarUserContent"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebarUserContent"] [data-testid="stCaptionContainer"] p,
[data-testid="stSidebarUserContent"] [role="radiogroup"] p { font-size: var(--fs-small) !important; line-height: 1.55; }
[data-testid="stSidebarUserContent"] [data-testid="stWidgetLabel"] p,
[data-testid="stSidebarUserContent"] [data-testid="stWidgetLabel"] [data-testid="stMarkdownContainer"] p {
  font-size: var(--fs-label) !important; font-weight: 600; color: var(--si-ink); }

/* ---------- typography ---------- */
html, body, .stApp, p, li, label, input, textarea, button { font-family: var(--si-sans); }
.stMarkdown p, .stMarkdown li { font-size: var(--fs-base); line-height: 1.65; color: var(--si-ink); }
h1, h2, h3, h4 { font-family: var(--si-serif) !important; color: var(--si-ink); letter-spacing: -0.01em; }
h2 { font-weight: 600 !important; }
h3 { font-weight: 600 !important; padding-top: 1.6rem !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: var(--si-muted) !important;
  font-size: var(--fs-small) !important; line-height: 1.55; }
[data-testid="stWidgetLabel"] p { font-size: var(--fs-small) !important; font-weight: 500; }
code { font-size: 0.85em !important; color: var(--si-ink) !important; background: #EEF1EF !important;
  border-radius: 4px; padding: 0.1em 0.35em !important; }

/* page headline: eyebrow (icon + step + page), serif title, muted subtitle, short crimson rule */
.si-eyebrow { display: flex; align-items: center; gap: 0.6rem; font-size: var(--fs-label); font-weight: 600;
  letter-spacing: 0.08em; text-transform: uppercase; color: var(--si-muted); margin-bottom: 0.65rem; }
.si-eyebrow svg { color: var(--si-crimson); }
.si-eyebrow .si-count { color: var(--si-crimson); }
h1.si-hero { font-family: var(--si-serif) !important; font-weight: 600 !important; color: var(--si-ink);
  font-size: clamp(2.1rem, 3.1vw, var(--fs-hero)) !important; line-height: 1.12 !important;
  letter-spacing: -0.015em; padding: 0 !important; margin: 0 !important; }
h1.si-hero [data-testid="stHeaderActionElements"] { display: none; }
.stMarkdown p.si-sub, p.si-sub { font-size: 1.25rem !important; line-height: 1.5; color: var(--si-muted) !important;
  margin: 0.5rem 0 0 !important; }
.si-rule { width: 56px; height: 3px; border-radius: 2px; background: var(--si-crimson); margin: 1.25rem 0 1.5rem; }

/* ---------- buttons ---------- */
button[data-testid^="stBaseButton"], [data-testid="stDownloadButton"] button, [data-testid="stFormSubmitButton"] button {
  border-radius: 8px !important; padding: 0.55rem 1.1rem !important; min-height: 2.6rem; }
button[data-testid^="stBaseButton"] p, [data-testid="stDownloadButton"] button p,
[data-testid="stFormSubmitButton"] button p { font-size: var(--fs-small) !important; font-weight: 600; }
button[data-testid^="stBaseButton-secondary"], [data-testid="stDownloadButton"] button {
  background: #FFFFFF !important; border: 1px solid #C9D1CC !important; color: var(--si-ink) !important; }
button[data-testid^="stBaseButton-secondary"]:hover, [data-testid="stDownloadButton"] button:hover {
  border-color: var(--si-forest) !important; color: var(--si-forest) !important; background: #F4F8F6 !important; }
button[data-testid^="stBaseButton"]:disabled { opacity: 0.45; }

/* ---------- tabs ---------- */
[data-testid="stTabs"] [role="tablist"] { gap: 1.75rem; border-bottom: 1px solid var(--si-border); }
[data-testid="stTab"] { background: transparent !important; padding-bottom: 0.55rem; }
[data-testid="stTab"] p { font-size: var(--fs-base) !important; font-weight: 600; color: var(--si-muted) !important; }
[data-testid="stTab"]:hover p, [data-testid="stTab"][aria-selected="true"] p { color: var(--si-ink) !important; }
[data-testid="stTabs"] .react-aria-SelectionIndicator { background: var(--si-forest) !important; height: 3px !important; }
[data-baseweb="tab-highlight"] { background: var(--si-forest) !important; }

/* ---------- cards: metrics, forms, expanders, alerts ---------- */
[data-testid="stMetric"] { background: #FFFFFF; border: 1px solid var(--si-border); border-radius: var(--si-radius);
  padding: 1.05rem 1.25rem; box-shadow: var(--si-shadow); height: 100%; }
[data-testid="stMetricLabel"] p { font-size: var(--fs-label) !important; font-weight: 600; color: var(--si-muted); }
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] *,
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {  /* wrap long values instead of cutting them off */
  white-space: normal !important; overflow: visible !important; text-overflow: clip !important; }
[data-testid="stMetricValue"] { font-weight: 700; font-size: 1.875rem !important; line-height: 1.2; color: var(--si-ink); }
[data-testid="stMetricDelta"] div { font-size: var(--fs-label) !important; }
[data-testid="stMetricDelta"], [data-testid="stMetricDelta"] * { white-space: normal !important;
  overflow: visible !important; text-overflow: clip !important; }
[data-testid="stForm"] { border: 1px solid var(--si-border) !important; background: #FFFFFF;
  border-radius: var(--si-radius); box-shadow: var(--si-shadow); padding: 1.25rem 1.4rem; }
[data-testid="stExpander"] details { border: 1px solid var(--si-border) !important; border-radius: var(--si-radius);
  background: #FFFFFF; }
[data-testid="stExpander"] summary p { font-size: var(--fs-base); font-weight: 600; }
[data-testid="stAlertContainer"] { border-radius: 10px; }
[data-testid="stAlertContainer"] p { font-size: var(--fs-base); line-height: 1.6; }

/* ---------- tables ---------- */
[data-testid="stTable"] table { border-collapse: collapse; width: 100%; }
[data-testid="stTable"] th { font-size: var(--fs-label); font-weight: 600; color: var(--si-muted) !important;
  background: #F3F5F4 !important; border-color: var(--si-border) !important; text-align: left !important; }
[data-testid="stTable"] td { border-color: var(--si-border) !important; font-size: var(--fs-small); line-height: 1.5;
  vertical-align: top; }
[data-testid="stTable"] tbody th { color: var(--si-ink) !important; font-size: var(--fs-small); font-weight: 600;
  background: #FFFFFF !important; }
[data-testid="stDataFrame"] { border: 1px solid var(--si-border); border-radius: 10px; }

/* ---------- inputs ---------- */
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="textarea"] { border-radius: 8px !important; }
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea, [data-baseweb="select"] div { font-size: var(--fs-base); }

/* ---------- Transformation page building blocks ---------- */
.si-grid { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); margin: 0.5rem 0 1.25rem; }
.si-card { background: #FFFFFF; border: 1px solid var(--si-border); border-radius: var(--si-radius);
  padding: 1.1rem 1.25rem; box-shadow: var(--si-shadow); }
.si-card h4 { font-family: var(--si-sans) !important; font-size: var(--fs-base) !important; font-weight: 700 !important;
  margin: 0 0 0.35rem !important; padding: 0 !important; color: var(--si-ink); }
.si-card p { font-size: var(--fs-small) !important; line-height: 1.55 !important; color: var(--si-muted) !important;
  margin: 0 !important; }
.si-card .si-tag { display: inline-block; font-size: 0.8125rem; font-weight: 600; padding: 0.15rem 0.55rem;
  border-radius: 999px; background: var(--si-forest-soft); color: var(--si-forest); margin-bottom: 0.55rem; }
.si-card.si-pain .si-tag { background: #FBEAEA; color: var(--si-crimson); }
.si-card.si-key { border-color: var(--si-forest); box-shadow: 0 0 0 1px var(--si-forest) inset; }
.si-layer { display: grid; grid-template-columns: 220px 1fr; gap: 1rem; align-items: start;
  border-bottom: 1px solid var(--si-border); padding: 0.85rem 0; }
.si-layer:last-child { border-bottom: none; }
.si-layer b { font-size: var(--fs-base); }
.si-layer span { font-size: var(--fs-small); color: var(--si-muted); line-height: 1.55; }
.si-table { width: 100%; border-collapse: separate; border-spacing: 0; border: 1px solid var(--si-border);
  border-radius: var(--si-radius); overflow: hidden; margin: 0.25rem 0 1rem; font-size: var(--fs-small); }
.si-table th { background: #F3F5F4; color: var(--si-muted); font-weight: 600; font-size: var(--fs-label); text-align: left;
  padding: 0.7rem 0.85rem; border-bottom: 1px solid var(--si-border); vertical-align: bottom; }
.si-table td { padding: 0.7rem 0.85rem; border-bottom: 1px solid var(--si-border); vertical-align: top; line-height: 1.5;
  color: var(--si-ink); }
.si-table tr:last-child td { border-bottom: none; }
.si-table td:first-child { font-weight: 600; }
.si-table tr.si-hl td { background: #F1F7F4; }
.si-map { width: 100%; max-width: 1180px; margin: 0.5rem 0 0.75rem; }
.si-map svg { width: 100%; height: auto; display: block; }
.si-legend { display: flex; flex-wrap: wrap; gap: 1.25rem; font-size: var(--fs-small); color: var(--si-muted);
  margin: 0.25rem 0 1rem; }
.si-legend i { display: inline-block; width: 14px; height: 14px; border-radius: 4px; margin-right: 0.45rem;
  vertical-align: -2px; border: 1.5px solid; }
</style>
"""


def inject() -> None:
    """Add the custom styling to the page (called once per run from app.py)."""
    st.html(CSS)
    st.html(_nav_icon_css())


def page_title(page: str, title: str, subtitle: str = "") -> None:
    """Page headline: an eyebrow (icon, step number, page name), a serif title and an optional subtitle."""
    number = PAGES.index(page) + 1 if page in PAGES else 0
    count = f"{number:02d} / {len(PAGES):02d}" if number else ""
    sub = f'<p class="si-sub">{html.escape(subtitle)}</p>' if subtitle else ""
    st.markdown(
        f'<div class="si-eyebrow">{icon_svg(page, 18)}<span class="si-count">{count}</span>'
        f'<span>·</span><span class="si-name">{html.escape(page)}</span></div>'
        f'<h1 class="si-hero">{html.escape(title)}</h1>{sub}<div class="si-rule"></div>',
        unsafe_allow_html=True)


def table(df, highlight=None, cell_style=None) -> None:
    """A clean, wrapping HTML table (one header row, first column bold).

    highlight: function(row) -> bool, rows to tint. cell_style: dict column -> function(value) -> CSS text.
    """
    head = "".join(f"<th>{html.escape(str(c))}</th>" for c in df.columns)
    rows = []
    for _, row in df.iterrows():
        cells = []
        for col in df.columns:
            css = (cell_style or {}).get(col)
            style = f' style="{css(row[col])}"' if css else ""
            cells.append(f"<td{style}>{html.escape(str(row[col]))}</td>")
        cls = ' class="si-hl"' if highlight and highlight(row) else ""
        rows.append(f"<tr{cls}>{''.join(cells)}</tr>")
    st.html(f'<table class="si-table"><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table>')


def cards(items: list[dict], css_class: str = "") -> None:
    """A responsive grid of small cards. Each item: title, text, optional tag and optional kind ('pain' or 'key')."""
    parts = []
    for it in items:
        kind = f" si-{it['kind']}" if it.get("kind") else ""
        tag = f'<span class="si-tag">{html.escape(it["tag"])}</span>' if it.get("tag") else ""
        parts.append(f'<div class="si-card{kind}">{tag}<h4>{html.escape(it["title"])}</h4>'
                     f'<p>{html.escape(it["text"])}</p></div>')
    st.html(f'<div class="si-grid {css_class}">{"".join(parts)}</div>')


# ---------------------------------------------------------------------------------------------
# Process maps (vertical swimlanes), drawn as SVG so they stay sharp at any size
# ---------------------------------------------------------------------------------------------
_LANE_W, _HEAD_H, _ROW_H, _BOX_H, _PAD = 260, 62, 128, 94, 16
_KIND_STYLE = {  # fill, border
    "manual": ("#FFFFFF", "#9AA59F"),
    "auto": (FOREST_SOFT, FOREST),
    "human": ("#FFF7E6", "#B07400"),
    "start": ("#F3F5F4", "#9AA59F"),
}


def _wrap(text: str, width: int) -> list[str]:
    return textwrap.wrap(text, width=width, break_long_words=False) or [""]


def process_map_svg(lanes: list[str], steps: list[dict], edges: list[tuple]) -> str:
    """A vertical swimlane diagram.

    lanes: column titles. steps: dicts with id, lane (index), row, title, detail, kind
    ('manual', 'auto', 'human', 'start') and optional pain (a short code such as 'P1', drawn as a red badge).
    edges: (from_id, to_id) or (from_id, to_id, label).
    """
    rows = max(s["row"] for s in steps) + 1
    width = _LANE_W * len(lanes)
    height = _HEAD_H + rows * _ROW_H + 8
    by_id = {s["id"]: s for s in steps}
    mid_ = "si-arrow-" + "-".join(s["id"] for s in steps[:2])  # unique per map: a hidden tab's marker would not draw
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
           f'font-family="Inter, Segoe UI, sans-serif">',
           f'<defs><marker id="{mid_}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
           f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{MUTED}"/></marker></defs>']
    for i, lane in enumerate(lanes):  # lane backgrounds and headers
        x = i * _LANE_W
        fill = "#FAFBFA" if i % 2 == 0 else "#FFFFFF"
        out.append(f'<rect x="{x}" y="0" width="{_LANE_W}" height="{height}" fill="{fill}"/>')
        out.append(f'<rect x="{x}" y="0" width="{_LANE_W}" height="{_HEAD_H - 10}" fill="#F0F3F1"/>')
        head = _wrap(lane, 24)[:2]
        for j, line in enumerate(head):
            y = (_HEAD_H - 10) / 2 + (j - (len(head) - 1) / 2) * 19 + 6
            out.append(f'<text x="{x + _LANE_W / 2}" y="{y}" text-anchor="middle" font-size="16" '
                       f'font-weight="700" fill="{INK}">{html.escape(line)}</text>')
        if i:
            out.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{height}" stroke="{BORDER}" stroke-width="1"/>')

    def box_xy(s):
        return s["lane"] * _LANE_W + _PAD, _HEAD_H + s["row"] * _ROW_H + 8

    for edge in edges:  # connectors first, so boxes sit on top
        a, b = by_id[edge[0]], by_id[edge[1]]
        ax, ay = box_xy(a)
        bx, by = box_xy(b)
        w = _LANE_W - 2 * _PAD
        if a["row"] == b["row"]:  # side by side: horizontal arrow
            left_to_right = bx > ax
            x1 = ax + w if left_to_right else ax
            x2 = bx if left_to_right else bx + w
            y = ay + _BOX_H / 2
            path = f"M{x1} {y} L{x2} {y}"
            lx, ly = (x1 + x2) / 2, y - 8
        else:
            x1, y1 = ax + w / 2, ay + _BOX_H
            x2, y2 = bx + w / 2, by
            mid = y1 + (y2 - y1) / 2
            path = f"M{x1} {y1} L{x2} {y2}" if x1 == x2 else f"M{x1} {y1} L{x1} {mid} L{x2} {mid} L{x2} {y2}"
        out.append(f'<path d="{path}" fill="none" stroke="{MUTED}" stroke-width="1.6" marker-end="url(#{mid_})"/>')
        if len(edge) > 2 and edge[2]:
            if a["row"] == b["row"]:  # above a horizontal arrow
                anchor = "middle"
            elif x1 == x2:  # left of a straight downward arrow
                lx, ly, anchor = x1 - 8, mid + 5, "end"
            else:  # above the elbow, next to the box it points to
                lx, ly = (x2 - 10, mid - 7) if x2 > x1 else (x2 + 10, mid - 7)
                anchor = "end" if x2 > x1 else "start"
            out.append(f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" font-size="14" font-weight="600" '
                       f'fill="{MUTED}" paint-order="stroke" stroke="#FFFFFF" stroke-width="4">'
                       f'{html.escape(edge[2])}</text>')

    for s in steps:
        x, y = box_xy(s)
        w = _LANE_W - 2 * _PAD
        fill, stroke = _KIND_STYLE.get(s.get("kind", "manual"), _KIND_STYLE["manual"])
        dash = ' stroke-dasharray="5 4"' if s.get("kind") == "start" else ""
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{_BOX_H}" rx="10" fill="{fill}" stroke="{stroke}" '
                   f'stroke-width="1.5"{dash}/>')
        lines = [(t, True) for t in _wrap(s["title"], 23)[:2]] + [(t, False) for t in _wrap(s.get("detail", ""), 28)]
        lines = [ln for ln in lines if ln[0]][:4]
        top = y + _BOX_H / 2 - (len(lines) - 1) * 9.75 + 5.5
        for k, (text, bold) in enumerate(lines):
            out.append(f'<text x="{x + 12}" y="{top + k * 19.5}" font-size="{16.5 if bold else 14.5}" '
                       f'font-weight="{700 if bold else 400}" fill="{INK if bold else MUTED}">{html.escape(text)}</text>')
        if s.get("pain"):  # red circle: a pain point of the AS-IS process
            cx, cy = x + w - 4, y + 4
            out.append(f'<circle cx="{cx}" cy="{cy}" r="14" fill="{CRIMSON}"/>'
                       f'<text x="{cx}" y="{cy + 4.5}" text-anchor="middle" font-size="13" font-weight="700" '
                       f'fill="#FFFFFF">{html.escape(s["pain"])}</text>')
        if s.get("fix"):  # green pill: the pain points this TO-BE step removes
            label = s["fix"]
            pw = 16 + 8.4 * len(label)
            px, py = x + w - pw + 8, y - 11
            out.append(f'<rect x="{px}" y="{py}" width="{pw}" height="22" rx="11" fill="{FOREST}"/>'
                       f'<text x="{px + pw / 2}" y="{py + 15.5}" text-anchor="middle" font-size="13" '
                       f'font-weight="700" fill="#FFFFFF">{html.escape(label)}</text>')
    out.append("</svg>")
    return "".join(out)


def process_map(lanes: list[str], steps: list[dict], edges: list[tuple], max_width: int = 1100) -> None:
    """Show a swimlane process map with a legend for the kinds of step it uses."""
    # st.markdown keeps inline SVG (st.html's sanitiser removes it), and the SVG text then uses the page fonts.
    st.markdown(f'<div class="si-map" style="max-width:{max_width}px">{process_map_svg(lanes, steps, edges)}</div>',
                unsafe_allow_html=True)
    kinds = {s.get("kind", "manual") for s in steps}
    items = [('<i style="background:#FFFFFF;border-color:#9AA59F"></i>Manual step', "manual" in kinds),
             (f'<i style="background:{FOREST_SOFT};border-color:{FOREST}"></i>Automated by SmartInbox', "auto" in kinds),
             ('<i style="background:#FFF7E6;border-color:#B07400"></i>Human decision', "human" in kinds),
             (f'<i style="background:{CRIMSON};border-color:{CRIMSON};border-radius:50%"></i>Pain point',
              any(s.get("pain") for s in steps)),
             (f'<i style="background:{FOREST};border-color:{FOREST};border-radius:7px;width:24px"></i>'
              'Pain points this step removes', any(s.get("fix") for s in steps))]
    st.html('<div class="si-legend">' + "".join(f"<span>{h}</span>" for h, show in items if show) + "</div>")


def style_figure(fig, height: int | None = None):
    """Light, minimal Plotly styling to match the theme (white background, hairline grid, theme fonts)."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", color=MUTED, size=14),
        title_font=dict(family="Source Serif 4, Georgia, serif", color=INK, size=19),
        title_x=0, title_xanchor="left",
        legend=dict(font=dict(color=INK, size=14), bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=BORDER, font=dict(color=INK, size=14)),
    )
    fig.update_xaxes(automargin=True, gridcolor="#EDF0EE", linecolor="#C9D1CC", zerolinecolor="#DDE2DF",
                     tickfont=dict(color=MUTED, size=13), title_font=dict(size=14, color=MUTED))
    fig.update_yaxes(automargin=True, gridcolor="#EDF0EE", linecolor="#C9D1CC", zerolinecolor="#DDE2DF",
                     tickfont=dict(color=INK, size=13), title_font=dict(size=14, color=MUTED))
    if height:
        fig.update_layout(height=height)
    return fig
