"""Inbox: every analysed email with filters, reasons and a suggested reply."""

import pandas as pd
import streamlit as st

from smartinbox import config, database, services, ui
from smartinbox.reply_suggester import suggest_reply

ui.ensure_synthetic_data()
source = ui.source_picker()
now = ui.now_picker(source)
conn = ui.get_conn()

st.title("📥 Inbox")
ui.synthetic_banner(source)
inbox = services.with_buckets(database.load_inbox(conn, source), now)

# ---------------- filters ----------------
with st.expander("🔎 Filters", expanded=True):
    c1, c2, c3 = st.columns(3)
    cats = c1.multiselect("Category", config.CATEGORIES)
    prios = c2.multiselect("Priority", config.PRIORITIES)
    acts = c3.multiselect("Action", config.ACTIONS)
    c4, c5, c6 = st.columns(3)
    buckets = c4.multiselect("Timeline", ["Overdue", "Due today", "Upcoming", "Done", "No deadline"])
    search = c5.text_input("Search subject, body or sender")
    only_review = c6.checkbox("Only emails needing review")

view = inbox
if cats:
    view = view[view.category.isin(cats)]
if prios:
    view = view[view.priority.isin(prios)]
if acts:
    view = view[view.action.isin(acts)]
if buckets:
    view = view[view.bucket.isin(buckets)]
if only_review:
    view = view[view.needs_review & (view.reviewed == 0)]
if search:
    s = search.lower()
    view = view[view.subject.str.lower().str.contains(s, regex=False)
                | view.body.str.lower().str.contains(s, regex=False)
                | view.sender_email.str.lower().str.contains(s, regex=False)
                | view.sender_name.str.lower().str.contains(s, regex=False)]

st.markdown(f"Showing **{len(view)}** of {len(inbox)} emails. Click a row to see the details.")
table = pd.DataFrame({
    "Received": view.received_at.dt.strftime("%a %d %b %H:%M"),
    "From": view.sender_name,
    "Subject": view.subject,
    "Category": view.category,
    "Priority": view.priority.map(ui.label_chip),
    "Action": view.action,
    "Reply by": view.due_at.dt.strftime("%a %d %b %H:%M").fillna("–"),
    "Timeline": view.bucket,
    "Review": view.needs_review.map({True: "⚠️", False: ""}).where(view.reviewed == 0, "✔︎"),
})
event = st.dataframe(table, hide_index=True, on_select="rerun", selection_mode="single-row",
                     height=380, key="inbox_table")
st.download_button("⬇️ Download this list (CSV)", view.drop(columns=["body"]).to_csv(index=False),
                   file_name=f"smartinbox_{source}.csv", mime="text/csv")

# ---------------- details ----------------
rows = event.selection.rows if event and event.selection else []
if not rows:
    st.info("Select an email in the table to see why it was labelled this way and a suggested reply.")
    st.stop()

email = view.iloc[rows[0]].to_dict()
st.divider()
st.subheader(email["subject"])
st.caption(f"From **{email['sender_name']}** <{email['sender_email']}> · "
           f"received {email['received_at']:%A %d %B %Y, %H:%M}")
left, right = st.columns([3, 2])
with left:
    st.text(email["body"])
with right:
    due_text = "–" if pd.isna(email["due_at"]) else email["due_at"].strftime("%a %d %b %H:%M")
    st.markdown(f"**Category:** {email['category']} ({email['category_confidence']:.0%})  \n"
                f"**Priority:** {ui.label_chip(email['priority'])} (score {email['priority_score']})  \n"
                f"**Action:** {email['action']}  \n"
                f"**Reply by:** {due_text} ({email['due_reason']})  \n"
                f"**Status:** {email['status']} · {email['bucket']}")
    if email["needs_review"] and not email["reviewed"]:
        st.warning(f"Needs review: {email['review_reason']}. Check it on the Review Queue page.")
    with st.expander("Why?"):
        st.markdown(f"**Category:** {email['category_reason']}  \n**Action:** {email['action_reason']}  \n"
                    f"**Priority points:** {email['priority_reason']}")
    b1, b2 = st.columns(2)
    if email["status"] != "Done" and b1.button("✅ Mark as done", key=f"done_{email['email_id']}"):
        database.set_status(conn, email["email_id"], "Done")
        st.rerun()
    if email["status"] == "Done" and b2.button("↩️ Reopen", key=f"open_{email['email_id']}"):
        database.set_status(conn, email["email_id"], "Open")
        st.rerun()

st.text_area("Suggested reply (draft – copy it into your email program and edit before sending)",
             suggest_reply(email, now=now), height=200, key=f"reply_{email['email_id']}")
