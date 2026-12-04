"""Timeline: reply-by deadlines for every email that needs a response."""

import pandas as pd
import plotly.express as px
import streamlit as st

from smartinbox import config, database, services, theme, ui

ui.ensure_synthetic_data()
source = ui.source_picker()
now = ui.now_picker(source)
conn = ui.get_conn()

theme.page_title("Timeline", "Timeline", "what needs a response, and by when")
ui.synthetic_banner(source)
st.markdown(
    "Each email that needs a reply, follow-up or meeting action gets a **reply-by deadline**: the "
    "deadline written in the email if there is one (e.g. *“by end of day”*), otherwise a default "
    f"based on priority (High {config.SLA_HOURS['High']}h, Medium {config.SLA_HOURS['Medium']}h, "
    f"Low {config.SLA_HOURS['Low']}h). Now = **{now:%a %d %b %Y %H:%M}**.")

inbox = services.with_buckets(database.load_inbox(conn, source), now)
tracked = inbox[inbox.due_at.notna()].copy()

counts = tracked.bucket.value_counts()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Overdue", int(counts.get("Overdue", 0)))
c2.metric("Due today", int(counts.get("Due today", 0)))
c3.metric("Upcoming", int(counts.get("Upcoming", 0)))
c4.metric("Done", int(counts.get("Done", 0)))

open_items = tracked[tracked.bucket != "Done"]
if open_items.empty:
    st.success("Nothing waiting for a response.")
    st.stop()

# ---------------- chart ----------------
window_days = st.slider("Show deadlines within ± days of now", 1, 14, 7)
lo, hi = now - pd.Timedelta(days=window_days), now + pd.Timedelta(days=window_days)
chart = open_items[(open_items.due_at >= lo) & (open_items.due_at <= hi)]
fig = px.scatter(chart, x="due_at", y="priority", color="bucket", symbol="action",
                 hover_data={"subject": True, "sender_name": True, "due_at": "|%a %d %b %H:%M",
                             "priority": False, "bucket": False},
                 category_orders={"priority": config.PRIORITIES,
                                  "bucket": ["Overdue", "Due today", "Upcoming"]},
                 color_discrete_map=theme.TIMELINE_COLORS,
                 labels={"due_at": "Reply-by deadline", "priority": "Priority", "bucket": "Timeline"})
fig.add_vline(x=now, line_dash="dash", line_color=theme.SAGE, line_width=1)
fig.add_annotation(x=now, y=1.06, yref="paper", text="NOW", showarrow=False,
                   font=dict(color=theme.OFF_WHITE, size=11))
fig.update_traces(marker=dict(size=12, opacity=0.9, line=dict(width=1.5, color=theme.FOREST)))
fig.update_layout(height=360, margin=dict(l=10, r=10, t=30, b=10))
st.plotly_chart(theme.style_figure(fig), theme=None)
st.caption(f"{len(chart)} of {len(open_items)} open items fall inside this window.")

# ---------------- list with Done tick-boxes ----------------
st.subheader("Open items")
order = {"Overdue": 0, "Due today": 1, "Upcoming": 2}
open_items = open_items.assign(_o=open_items.bucket.map(order)).sort_values(["_o", "due_at"])
editor_df = pd.DataFrame({
    "Done": False,
    "Timeline": open_items.bucket.values,
    "Reply by": open_items.due_at.dt.strftime("%a %d %b %H:%M").values,
    "Priority": open_items.priority.map(ui.label_chip).values,
    "Action": open_items.action.values,
    "Subject": open_items.subject.values,
    "From": open_items.sender_name.values,
    "Why this deadline": open_items.due_reason.values,
}, index=open_items.email_id.values)
edited = st.data_editor(editor_df, hide_index=True, disabled=[c for c in editor_df.columns if c != "Done"],
                        height=420, key=f"timeline_editor_{source}")
ticked = edited.index[edited["Done"]].tolist()
if st.button(f"Mark {len(ticked)} ticked item(s) as done", disabled=not ticked, type="primary"):
    for eid in ticked:
        database.set_status(conn, eid, "Done")
    st.toast(f"Marked {len(ticked)} as done")
    st.rerun()

if source == "gmail":
    st.info("To put these deadlines in Google Calendar, or to refresh the Due labels in Gmail, "
            "use the 'Gmail & Calendar' page.")
