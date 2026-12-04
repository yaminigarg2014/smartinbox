"""Model Demo (home page): try an email and see the model check."""

import pandas as pd
import plotly.express as px
import streamlit as st

from smartinbox import config, evaluate, services, theme, ui
from smartinbox.reply_suggester import format_due

ui.ensure_synthetic_data()
model = ui.current_model()
WRITE_OWN = "Write my own email"

theme.page_title("Model Demo", "SmartInbox", "See the model working on one email")
st.markdown(
    "SmartInbox reads an email and decides its **category**, **priority** and **action**, "
    "works out a **reply-by deadline**, explains *why*, and drafts a reply for you to edit. "
    "Uncertain decisions go to the **Review Queue** for a person to check. "
    "Nothing is ever sent automatically.")

tab_try, tab_check = st.tabs(["Try an email", "Model check (accuracy on synthetic data)"])

# ---------------------------------------------------------------------------
# Try an email
# ---------------------------------------------------------------------------
with tab_try:
    challenge = pd.read_csv(config.CHALLENGE_CSV)
    options = [WRITE_OWN] + [f"{r.email_id}: {r.subject}" for r in challenge.itertuples()]
    pick = st.selectbox("Start from an example (hand-written challenge emails the model never trained on) "
                        "or write your own:", options, index=2)
    if pick == WRITE_OWN:
        example = {"sender_name": "", "sender_email": "", "subject": "", "body": ""}
        expected = None
    else:
        example = challenge[challenge.email_id == pick.split(": ")[0]].iloc[0].to_dict()
        expected = example

    with st.form("try_email"):
        c1, c2 = st.columns(2)
        sender_name = c1.text_input("Sender name", example["sender_name"])
        sender_email = c2.text_input("Sender email", example["sender_email"])
        subject = st.text_input("Subject", example["subject"])
        body = st.text_area("Body", example["body"], height=140)
        submitted = st.form_submit_button("Analyse email", type="primary")

    content_key = "demo_" + str(abs(hash((sender_name, sender_email, subject, body))))
    if submitted:
        st.session_state["demo_analysed"] = content_key  # remembered when the AI button reloads the page
    if submitted or not pick == WRITE_OWN or st.session_state.get("demo_analysed") == content_key:
        if not (subject.strip() or body.strip()):
            st.warning("Type a subject or a body first.")
        else:
            r = services.analyse_one(model, sender_name, sender_email, subject, body)
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Category", r["category"], f"{r['category_confidence']:.0%} confident",
                      delta_color="off")
            m2.metric("Priority", ui.label_chip(r["priority"]), f"score {r['priority_score']}/100",
                      delta_color="off")
            m3.metric("Action", r["action"], f"{r['action_confidence']:.0%} confident", delta_color="off")
            due = r["due_at"]
            m4.metric("Reply by", "No deadline" if pd.isna(due) else format_due(due, config.SYNTHETIC_NOW),
                      r["due_reason"], delta_color="off")
            if r["needs_review"]:
                st.warning(f"Would go to the Review Queue: {r['review_reason']}.")
            else:
                st.success("Confident enough to label automatically.")
            if expected is not None:
                hits = [expected[f"true_{k}"] == r[k] for k in ("category", "priority", "action")]
                st.info(f"**Hand-written label for this example:** {expected['true_category']} · "
                        f"{expected['true_priority']} · {expected['true_action']}. The model matched "
                        f"{sum(hits)} of 3. _(Tricky because: {expected['note']})_")
            with st.expander("Why did SmartInbox decide this?", expanded=True):
                st.markdown(f"**Category:** {r['category_reason']}")
                st.markdown(f"**Action:** {r['action_reason']}")
                st.markdown(f"**Priority points:** {r['priority_reason']}")
                st.markdown(f"**Deadline:** {r['due_reason']}")
            ui.reply_box(r, config.SYNTHETIC_NOW, key=content_key)
            st.caption("Dates are relative to the synthetic 'now' "
                       f"({config.SYNTHETIC_NOW:%a %d %b %Y %H:%M}).")

# ---------------------------------------------------------------------------
# Model check
# ---------------------------------------------------------------------------
with tab_check:
    st.warning(
        "**These are measured results on SYNTHETIC data.** The labels come from our own generator and "
        "rubric, and the same author wrote the templates, the rules and the challenge emails, so the "
        "figures are probably optimistic. They show the model working as designed, not how accurate "
        "it would be on a real inbox.")
    res = ui.get_evaluation()
    ds = res["dataset"]
    st.markdown(f"Trained on **{ds['train']}** synthetic emails. Tested on **{ds['test']}** emails built "
                f"from templates it never saw, and **{ds['challenge']}** hand-written challenge emails.")
    set_name = st.radio("Measured on", ["test", "challenge"], horizontal=True,
                        format_func={"test": "Held-out test set", "challenge": "Challenge set"}.get)
    r = res[set_name]
    hybrid = r["variants"]["Hybrid (used by the app)"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Category accuracy", f"{hybrid['category']['accuracy']:.1%}")
    c2.metric("Action accuracy", f"{hybrid['action']['accuracy']:.1%}")
    c3.metric("Priority accuracy", f"{hybrid['priority']['accuracy']:.1%}")
    c4.metric("High-priority recall", f"{hybrid['high_recall']:.0%}",
              f"{hybrid['n_true_high']} High emails", delta_color="off")
    st.caption(f"{r['review_rate']:.0%} of these emails would go to the Review Queue.")

    st.subheader("Does combining rules and machine learning help?")
    for task in ["category", "action", "priority"]:
        tbl = evaluate.summary_table(r, task)
        num = [c for c in tbl.columns if c != "Variant"]
        tbl[num] = tbl[num].apply(pd.to_numeric, errors="coerce")  # None -> NaN, shown as n/a
        st.markdown(f"**{task.title()}**")
        st.dataframe(tbl.style.format({c: "{:.1%}" for c in tbl.columns if c != "Variant"},
                                      na_rep="n/a"), hide_index=True)
    st.caption("For priority, each variant uses its own category/action predictions; the points "
               "system itself is the same.")

    st.subheader("Where does the category model get confused?")
    cm = hybrid["category"]["confusion"]
    fig = px.imshow(cm.values, x=[c.replace("pred: ", "") for c in cm.columns],
                    y=[i.replace("true: ", "") for i in cm.index], text_auto=True,
                    color_continuous_scale=theme.SEQUENTIAL, labels=dict(x="Predicted", y="True", color="Emails"))
    fig.update_layout(height=420, margin=dict(l=10, r=10, t=10, b=10))
    fig.update_traces(xgap=2, ygap=2)
    st.plotly_chart(theme.style_figure(fig), theme=None)
    st.dataframe(hybrid["category"]["per_class"].style.format(
        {"precision": "{:.1%}", "recall": "{:.1%}", "f1-score": "{:.1%}", "support": "{:.0f}"}))

    st.subheader("Does it still work when emails are written carelessly?")
    st.markdown("The same emails again, with random typos added to a growing share of words "
                "(letters swapped, dropped or doubled). A robust model should lose only a few points.")
    typo = ui.get_typo_test()[set_name]
    st.dataframe(ui.percent_table(typo), hide_index=True)
    clean, worst = typo.iloc[0], typo.iloc[-1]
    rose = worst["Category accuracy"] > clean["Category accuracy"]
    st.caption(f"With typos in {worst['Words with a typo']} of words: category accuracy "
               f"{clean['Category accuracy']:.1%} → {worst['Category accuracy']:.1%}, High-priority recall "
               f"{clean['High-priority recall']:.0%} → {worst['High-priority recall']:.0%}. "
               + ("Typos do not really make it better: the figure moves up and down by a few emails between "
                  "typo levels (see the table), so the honest reading is 'no real loss', not a gain. "
                  if rose else "")
               + "Uncertain emails go to the Review Queue more often, which is the safe reaction. "
               "Measured, synthetic data.")
    st.caption("Full results, including cross-validation: docs/model_results.md "
               "(regenerate with `python -m smartinbox.evaluate`).")
