"""Transformation: the business case behind SmartInbox, from the AS-IS process to the TO-BE design.

This page shows the thinking (landscape, stakeholders, diagnosis, alternatives, blueprint, technology
choices, value). The other pages show the working proof of concept. All text is in
smartinbox/business_case.py.
"""

import html

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from smartinbox import business_case as bc
from smartinbox import config, theme

theme.page_title("Transformation", "From inbox overload to a managed workflow",
                 "The business case behind SmartInbox: where we are, where we want to be, and why")

theme.cards([
    {"tag": "AS-IS", "kind": "pain", "title": "Email is managed from memory",
     "text": "One long list sorted by time. People scan it again and again, decide urgency in their heads "
             "and remember deadlines themselves. Requests get buried and replies are late."},
    {"tag": "TO-BE", "kind": "key", "title": "A managed workflow with a person in control",
     "text": "SmartInbox sorts, prioritises and schedules every email, explains why, and sends anything "
             "it is unsure about to a person. Drafts are offered; people decide and send."},
    {"tag": "Value", "title": "Measured, not promised",
     "text": "Each pain point maps to a KPI with a proposed target. Measured results sit next to the targets "
             "on the KPIs & Insights page; anything not yet measured is labelled as such."},
])

with st.expander("How this page answers the project brief"):
    theme.table(pd.DataFrame(bc.BRIEF_MAP, columns=["The brief asks us to", "Where to find it"]))

tabs = st.tabs(["1. Landscape", "2. Stakeholders", "3. AS-IS", "4. Alternatives", "5. TO-BE",
                "6. Technology", "7. Value & roadmap"])


def layers(rows: list[tuple[str, str]]) -> None:
    """Two-column list: a bold label and its explanation."""
    st.html("".join(f'<div class="si-layer"><b>{html.escape(a)}</b><span>{html.escape(b)}</span></div>'
                    for a, b in rows))


# ---------------------------------------------------------------------------------------------
with tabs[0]:
    st.markdown(bc.CONTEXT)
    st.subheader("Key processes that run on email")
    theme.cards(bc.PROCESSES)
    left, right = st.columns([1, 1], gap="large")
    with left:
        st.subheader("Dependencies")
        layers(bc.DEPENDENCIES)
    with right:
        st.subheader("Challenges")
        theme.cards(bc.CHALLENGES)
    st.subheader("What the synthetic inbox looks like")
    data = pd.read_csv(config.SYNTHETIC_CSV)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Emails over 14 days", len(data))
    c2.metric("Need a response", f"{data['true_action'].isin(config.ACTIONS_NEEDING_RESPONSE).mean():.0%}")
    c3.metric("High priority", f"{(data['true_priority'] == 'High').mean():.0%}")
    c4.metric("Promotions (noise)", f"{(data['true_category'] == 'Promotions').mean():.0%}")
    st.caption("Synthetic data designed for this project to resemble Alex Morgan's inbox. It is not measured "
               "at a real firm; a pilot would replace it with real (consented) figures.")

# ---------------------------------------------------------------------------------------------
with tabs[1]:
    st.info(bc.STAKEHOLDER_NOTE)
    left, right = st.columns([5, 4], gap="large")
    with left:
        st.subheader("Influence and interest")
        sh = pd.DataFrame(bc.STAKEHOLDERS)
        short = sh["Stakeholder"].str.replace(r"\s*\(.*\)", "", regex=True).str.split(" / ").str[0]
        fig = go.Figure(go.Scatter(
            x=sh["Interest"], y=sh["Influence"], mode="markers+text", text=short,
            # labels at the right edge sit left of their marker, so they are not cut off
            textposition=["middle left" if x >= 5 else "top center" for x in sh["Interest"]],
            marker=dict(size=16, color=theme.CHART_PRIMARY, line=dict(width=2, color="#FFFFFF")),
            textfont=dict(size=13, color=theme.INK), hovertemplate="%{text}<extra></extra>"))
        for x0, y0, label in [(5.45, 5.45, "Manage closely"), (0.55, 5.45, "Keep satisfied"),
                              (5.45, 0.55, "Keep informed"), (0.55, 0.55, "Monitor")]:
            fig.add_annotation(x=x0, y=y0, text=label, showarrow=False, font=dict(size=12, color=theme.MUTED),
                               xanchor="right" if x0 > 3 else "left", yanchor="top" if y0 > 3 else "bottom")
        fig.add_hline(y=3.5, line_color=theme.BORDER, line_width=1.5)
        fig.add_vline(x=3.5, line_color=theme.BORDER, line_width=1.5)
        fig.update_layout(height=420, margin=dict(l=10, r=10, t=10, b=10), showlegend=False,
                          xaxis=dict(title="Interest in the change (1 to 5)", range=[0.5, 5.5], dtick=1),
                          yaxis=dict(title="Influence on the decision (1 to 5)", range=[0.5, 5.6], dtick=1))
        st.plotly_chart(theme.style_figure(fig), theme=None, config={"displayModeBar": False})
    with right:
        st.subheader("How we engage them")
        layers([("Interviews", "Five 20-minute conversations: two inbox owners, a team lead, finance, IT."),
                ("Shadowing", "Watch one morning of email triage and time each step."),
                ("Survey", "Five questions on time spent, missed emails and trust in automation."),
                ("Co-design", "Users decide what goes to the Review Queue and what the labels say."),
                ("Pilot feedback", "Weekly check-ins and a usability survey after four weeks.")])
    st.subheader("Pain points, needs and expectations")
    theme.table(sh[["Stakeholder", "Pain points (hypothesis)", "Needs and expectations", "How engaged"]])

# ---------------------------------------------------------------------------------------------
with tabs[2]:
    st.markdown("How an email is handled **today**. Every step is manual, and six pain points (P1 to P6) "
                "slow the team down or put clients at risk.")
    theme.process_map(bc.AS_IS_LANES, bc.AS_IS_STEPS, bc.AS_IS_EDGES, max_width=900)
    st.subheader("Pain points and what the TO-BE does about them")
    theme.table(pd.DataFrame(bc.PAIN_POINTS))
    st.subheader("Where the waste is (lean view)")
    theme.cards(bc.WASTE)

# ---------------------------------------------------------------------------------------------
with tabs[3]:
    st.markdown("Automation is only one answer. We compared seven options, including **process redesign with "
                "no new technology**, buying software, and building with Gen-AI.")
    scores = pd.DataFrame(bc.weighted_scores())
    weights = " · ".join(f"{k} {v:.0%}" for k, v in bc.CRITERIA.items())
    scores["Score"] = scores["Score"].map("{:.2f}".format)
    theme.table(scores, highlight=lambda r: "chosen" in r["Type"])
    equal = max(bc.ALTERNATIVES, key=lambda a: sum(a["Scores"]))["Option"]
    st.caption(f"Scores are the team's judgement on a 1 to 5 scale (5 = best); Score is the weighted total. "
               f"Weights: {weights}. {bc.CRITERIA_MEANING} "
               f"Check: with equal weights the top option is still {equal}.")
    st.subheader("What would change our mind")
    for line in bc.WHAT_WOULD_CHANGE:
        st.markdown(f"- {line}")
    st.subheader("What stays manual and what is automated")
    theme.table(pd.DataFrame(bc.TASK_SPLIT))

# ---------------------------------------------------------------------------------------------
with tabs[4]:
    st.markdown("How an email is handled **with SmartInbox**. Routine work is automated, a person decides "
                "whenever the model is unsure, and nothing is sent without a person. Green badges show which "
                "pain points each step removes.")
    theme.process_map(bc.TO_BE_LANES, bc.TO_BE_STEPS, bc.TO_BE_EDGES, max_width=1100)
    st.subheader("Solution framework")
    layers(bc.FRAMEWORK)
    left, right = st.columns(2, gap="large")
    with left:
        st.subheader("Integration scope: now")
        for item in bc.SCOPE_IN:
            st.markdown(f"- {item}")
    with right:
        st.subheader("Out of scope: later or never")
        for item in bc.SCOPE_OUT:
            st.markdown(f"- {item}")

# ---------------------------------------------------------------------------------------------
with tabs[5]:
    st.subheader("Technology selection matrix")
    theme.table(pd.DataFrame(bc.TECH_MATRIX))
    st.caption("Complexity, cost, scalability and flexibility are the team's ratings for this project's size.")
    st.subheader("Selection strategy: five principles")
    theme.cards(bc.PRINCIPLES)
    st.subheader("How it would scale")
    layers(bc.SCALE_PATH)
    st.subheader("The role of Gen-AI")
    left, right = st.columns(2, gap="large")
    left.markdown(bc.GENAI_PRODUCT)
    right.markdown(bc.GENAI_PROCESS)

# ---------------------------------------------------------------------------------------------
with tabs[6]:
    st.subheader("Expected benefits and how each is measured")
    theme.cards(bc.BENEFITS)
    st.caption("Proposed targets are shown here; measured results are on the KPIs & Insights page.")
    left, right = st.columns(2, gap="large")
    with left:
        st.subheader("Costs")
        layers(bc.COSTS)
    with right:
        st.subheader("Main risks")
        layers(bc.RISKS)
    st.subheader("Roadmap")
    theme.cards(bc.ROADMAP)
    st.subheader("Implementation considerations")
    for line in bc.IMPLEMENTATION:
        st.markdown(f"- {line}")
