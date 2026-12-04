"""Review Queue: a person checks the decisions SmartInbox was unsure about."""

import streamlit as st

from smartinbox import config, database, theme, ui

ui.ensure_synthetic_data()
source = ui.source_picker()
conn = ui.get_conn()

theme.page_title("Review Queue", "Review", "Queue")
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
        with st.expander(f"{ui.label_chip(email['priority'])} · {email['subject']} — {email['sender_name']}"):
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
