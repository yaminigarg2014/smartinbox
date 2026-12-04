"""KPIs & Insights: the brief's business KPIs (target vs measured) and what is in the inbox."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from smartinbox import config, database, kpis, services, theme, ui


ui.ensure_synthetic_data()
source = ui.source_picker()
now = ui.now_picker(source)
conn = ui.get_conn()
inbox = services.with_buckets(database.load_inbox(conn, source), now)
results = ui.get_evaluation()

theme.page_title("KPIs & Insights", "KPIs", "& Insights")
st.markdown("How SmartInbox changes the email process, in numbers. Every figure is labelled as a "
            "**proposed target**, a **measured result** or an **estimate** – never mixed up.")


def status_colour(status: str) -> str:
    """Text colour for a KPI status (the symbol and words carry the meaning too, not colour alone)."""
    marks = {"✓": "#4FC1AC", "△": "#E0B060", "✕": "#E67571"}
    return f"color: {marks.get(str(status)[:1], theme.SAGE)}"


def bar(counts: pd.Series, title: str):
    """Horizontal bar chart with value labels (single series, so no legend)."""
    counts = counts.sort_values()
    fig = go.Figure(go.Bar(x=counts.values, y=counts.index, orientation="h", marker_color=theme.CHART_CRIMSON, marker_cornerradius=4,
                           text=counts.values, textposition="outside", cliponaxis=False,
                           hovertemplate="%{y}: %{x} emails<extra></extra>"))
    fig.update_layout(title=dict(text=title), height=60 + 38 * len(counts),
                      margin=dict(l=10, r=40, t=40, b=10), bargap=0.35,
                      xaxis=dict(showgrid=True, zeroline=False, title=None),
                      yaxis=dict(title=None))
    fig.update_traces(textfont=dict(color=theme.OFF_WHITE))
    return theme.style_figure(fig)


tab_kpi, tab_insight, tab_time = st.tabs(["Business KPIs", "Inbox insights", "Time saved (estimate)"])

# ---------------------------------------------------------------------------
# Time-saved assumptions (on their own tab, but the KPI table needs the result)
# ---------------------------------------------------------------------------
with tab_time:
    st.warning("**This is an ESTIMATE, not a measured result.** It multiplies the measured automation rate "
               "by minutes-per-email ASSUMPTIONS. Move the sliders to your own assumptions; a real "
               "figure needs timing people before and after (see docs/business_notes.md).")
    auto_rate = 1 - results["test"]["review_rate"]
    d = kpis.TimeAssumptions()
    c1, c2 = st.columns(2)
    a = kpis.TimeAssumptions(
        emails_per_day=c1.slider("Emails per person per day", 10, 300, d.emails_per_day, 10),
        manual_minutes=c1.slider("Minutes per email today (read, judge, remember deadline)",
                                 0.2, 5.0, d.manual_minutes, 0.1),
        auto_minutes=c2.slider("Minutes per email SmartInbox labels confidently", 0.0, 3.0, d.auto_minutes, 0.1),
        review_minutes=c2.slider("Minutes per email sent to the Review Queue", 0.0, 5.0, d.review_minutes, 0.1))
    est = kpis.time_saved(auto_rate, a)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Triage time today", f"{est['before']:.0f} min/day")
    m2.metric("With SmartInbox", f"{est['after']:.0f} min/day")
    m3.metric("Estimated saving", f"{est['share']:.0%}", f"{est['saved']:.0f} min/day", delta_color="off")
    m4.metric("Per person per month", f"{est['hours_per_month']:.0f} hours", "≈21 working days",
              delta_color="off")
    st.caption(f"Uses the measured automation rate on the synthetic test set: {auto_rate:.1%} of emails "
               "labelled without review. Everything else on this tab is an assumption.")

# ---------------------------------------------------------------------------
# KPI table
# ---------------------------------------------------------------------------
with tab_kpi:
    st.info("**Proposed target** = our assumption of 'good enough'. **Measured** = computed by running "
            "the model on synthetic emails it never trained on (real numbers, synthetic data, so probably "
            "optimistic). **Estimate** and **Not measured** are shown as such.")
    table = kpis.kpi_table(results, inbox, est["share"])
    order = ["KPI", "Status", "Proposed target", "Measured: test set", "Measured: challenge set", "Why it matters"]
    st.table(table[order].set_index("KPI").style.map(status_colour, subset=["Status"]))
    met = table["Status"].str.startswith("✓").sum()
    st.markdown(f"**{met} of {len(table)} KPIs meet their proposed target** on the measurements we have. "
                "The rest are partly met, estimates, or not yet measured – which is itself useful: it "
                "shows exactly what a real pilot would still need to prove.")
    with st.expander("How would a real pilot measure the missing KPIs?"):
        st.markdown(
            "- **Time saved:** time 5–10 people triaging a morning's email for one week without SmartInbox "
            "and one week with it.\n"
            "- **User satisfaction:** a short survey after the pilot (e.g. the 10-question System Usability "
            "Scale, target ≥ 68), plus 'Would you keep using it?'.\n"
            "- **Accuracy on real email:** have users confirm or correct labels in the Review Queue for "
            "two weeks; the correction log already records every decision.\n"
            "- **Live Gmail & Calendar:** finish the remaining steps of docs/LIVE_TEST_CHECKLIST.md.")

# ---------------------------------------------------------------------------
# Inbox insights
# ---------------------------------------------------------------------------
with tab_insight:
    ui.synthetic_banner(source)
    needing = inbox[inbox["action"].isin(config.ACTIONS_NEEDING_RESPONSE)]
    open_needing = needing[needing["status"] != "Done"]
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Emails", len(inbox))
    c2.metric("Need a response", len(needing))
    c3.metric("Overdue", int((inbox["bucket"] == "Overdue").sum()))
    c4.metric("Due today", int((inbox["bucket"] == "Due today").sum()))
    c5.metric("Waiting for review", int((inbox["needs_review"] & (inbox["reviewed"] == 0)).sum()))

    left, right = st.columns(2)
    left.plotly_chart(bar(inbox["category"].value_counts(), "Emails by category"),
                      width="stretch", theme=None)
    right.plotly_chart(bar(inbox["action"].value_counts(), "What the emails need from you"),
                       width="stretch", theme=None)
    left.plotly_chart(bar(open_needing["category"].value_counts(), "Open responses by category"),
                      width="stretch", theme=None)
    high = inbox[inbox["priority"] == "High"]
    right.plotly_chart(bar(high["bucket"].value_counts(), "High-priority emails by deadline status"),
                       width="stretch", theme=None)
    with st.expander("Table view of these numbers"):
        st.dataframe(pd.crosstab(inbox["category"], inbox["priority"], margins=True, margins_name="Total")
                     [[p for p in config.PRIORITIES if p in set(inbox["priority"])] + ["Total"]],
                     width="stretch")
