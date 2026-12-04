"""Review Queue: a person checks the decisions SmartInbox was unsure about."""

import pandas as pd
import streamlit as st

from smartinbox import config, database, learning, theme, ui

ui.ensure_synthetic_data()
source = ui.source_picker()
conn = ui.get_conn()

theme.page_title("Review Queue", "Review Queue", "A person checks what the model is unsure about")
ui.synthetic_banner(source)
st.markdown(
    "SmartInbox sends an email here when the model is not confident, or when a rule and the model "
    "disagree. Confirm the labels or correct them; every decision is logged. Corrected emails get "
    "a new deadline straight away.")

inbox = database.load_inbox(conn, source)
queue = inbox[inbox.needs_review & (inbox.reviewed == 0)].sort_values("received_at", ascending=False)
done = int((inbox.reviewed == 1).sum())
c1, c2 = st.columns(2)
c1.metric("Waiting for review", len(queue))
c2.metric("Already reviewed", done)

if queue.empty:
    st.success("Nothing to review.")
else:
    page_size = 10
    st.caption(f"Showing the {min(page_size, len(queue))} newest. Saving one loads the next.")
    for email in queue.head(page_size).to_dict("records"):
        eid = email["email_id"]
        with st.expander(f"{ui.label_chip(email['priority'])} · {email['subject']} · from {email['sender_name']}"):
            st.caption(f"Why it is here: {email['review_reason']}. {email['category_reason']}")
            st.text(email["body"][:1200])
            with st.form(f"review_{eid}"):
                c1, c2, c3 = st.columns(3)
                cat = c1.selectbox("Category", config.CATEGORIES,
                                   index=config.CATEGORIES.index(email["category"]))
                prio = c2.selectbox("Priority", config.PRIORITIES,
                                    index=config.PRIORITIES.index(email["priority"]))
                act = c3.selectbox("Action", config.ACTIONS, index=config.ACTIONS.index(email["action"]))
                if st.form_submit_button("Save (confirm or correct)", type="primary"):
                    changed = database.apply_correction(conn, eid, cat, prio, act)
                    st.toast("Corrected: " + ", ".join(changed) if changed else "Confirmed as correct")
                    st.rerun()

log = database.feedback_log(conn)
log = log[log.email_id.isin(inbox.email_id)]
if not log.empty:
    with st.expander(f"Decision log ({len(log)} entries)"):
        st.dataframe(log[["created_at", "email_id", "field", "old_value", "new_value"]], hide_index=True)

# ---------------------------------------------------------------------------
# Learn from the reviews (retrain, measure, then a person decides)
# ---------------------------------------------------------------------------
st.subheader("Learn from the reviews")
st.markdown(
    "Every email a person confirms or corrects becomes a new labelled example. SmartInbox can retrain "
    "with them and **measure the result first**, on emails it did not learn from. A person then decides "
    "whether to use the retrained model.")
examples = learning.reviewed_examples(inbox)
b1, b2 = st.columns(2)
retrain = b1.button(f"Retrain with {len(examples)} reviewed email(s)", disabled=examples.empty,
                    type="primary", key="retrain_btn")
simulate = False
if source == "synthetic":
    simulate = b2.button("Simulate: a person reviews the whole queue", disabled=queue.empty, key="simulate_btn",
                         help="Synthetic data only. Labels every email still in the queue with the synthetic "
                              "answer key, without saving anything, to show what the learning loop can achieve.")
if retrain or simulate:
    extra = examples if retrain else learning.simulated_review(inbox, pd.read_csv(config.SYNTHETIC_CSV))
    with st.spinner(f"Retraining with {len(extra)} extra example(s) and measuring (about 10 seconds)..."):
        result = learning.retrain_and_compare(extra)
    st.session_state["retrain_result"] = {**result, "simulation": bool(simulate), "source": source}

result = st.session_state.get("retrain_result")
if result and result["source"] == source:
    kind = ("SIMULATION: the queue labelled with the synthetic answer key (nothing was saved)"
            if result["simulation"] else "your reviewed emails")
    st.markdown(f"**Before** = trained on {result['n_train_before']} synthetic training emails. "
                f"**After** = the same plus {result['n_examples']} examples from {kind}.")
    table = result["table"]
    st.table(table.set_index(["Measured on", "Metric"]).style.format(
        {"Before": "{:.1%}", "After": "{:.1%}", "Change (points)": "{:+.1f}"}))
    st.caption("Measured, synthetic data. Reviewed emails that belong to the test set are removed from it "
               "for both models, so the retrained model is never scored on an email it learned from. "
               "Small samples move the numbers only a little; a change of a few points can be chance.")
    if result["simulation"]:
        st.info("This was a simulation, so it cannot be adopted. Review emails above, then retrain with them.")
    elif st.session_state.get("adopted_model") is result["model"]:
        st.success("The retrained model is now used for new analyses in this session (Model Demo and Gmail "
                   "fetch). Restarting the app goes back to the original model.")
    elif st.button("Use the retrained model for new analyses", key="adopt_btn"):
        st.session_state["adopted_model"] = result["model"]
        st.rerun()
