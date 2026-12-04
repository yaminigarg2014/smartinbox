"""Gmail & Calendar: read the TEST account, preview and apply labels, add deadlines to Calendar.

Works only when SmartInbox runs on your own computer with your test account
connected (see README, "Part 3"). The online demo never connects to Gmail.
"""

from datetime import datetime

import streamlit as st

from smartinbox import calendar_client, config, database, labeler, services, theme, ui
from smartinbox.gmail_auth import CALENDAR_SCOPE, GoogleSetupError

ui.ensure_synthetic_data()
conn = ui.get_conn()

theme.page_title("Gmail & Calendar", "Gmail & Calendar", "Connect a separate test account (runs on your laptop only)")
st.markdown(
    "**Safety rules:** SmartInbox only ever *adds or removes its own `SmartInbox/…` labels* and "
    "*creates or updates its own `[SmartInbox]` calendar events*. It never sends, deletes, archives "
    "or marks emails as read, never invites anyone, and refuses any account except the test account "
    "in your `.env` file. Every change is previewed first and needs you to type the account address.")

status = services.google_status()
if status.running_in_cloud:
    st.info("This is the online demo, which uses synthetic data only. Gmail and Google Calendar work "
            "only when you run SmartInbox on your own laptop with a separate test account. See the "
            "README on GitHub.")
    st.stop()

# ---------------- setup checklist ----------------
checks = [
    (status.has_credentials_file, "`credentials.json` from Google Cloud is in the SmartInbox folder",
     "Follow docs/GOOGLE_SETUP.md, steps 1 to 6."),
    (bool(status.test_account), f"Test account set in `.env`: **{status.test_account or 'not set'}**",
     "Open `.env` in Notepad and set SMARTINBOX_TEST_ACCOUNT=your.test.account@gmail.com"),
    (status.has_token, "Signed in once with `connect_gmail.bat` (`token.json` exists)",
     "Close the app, double-click connect_gmail.bat, sign in with the TEST account, restart the app."),
]
with st.expander("Setup checklist", expanded=not status.ready):
    for ok, text, fix in checks:
        st.markdown(("✓ " if ok else "✕ ") + text + ("" if ok else f"  \n  ↳ {fix}"))
if not status.ready:
    st.warning("Finish the checklist above to use Gmail and Calendar. The synthetic inbox works without it.")
    st.stop()

# ---------------- connect + account guard ----------------
if st.button("Reconnect to Google") or "google" not in st.session_state:
    try:
        with st.spinner("Connecting to Google..."):
            st.session_state["google"] = services.connect_google()
            st.session_state.pop("label_names", None)
    except GoogleSetupError as exc:
        st.error(str(exc))
        st.stop()
    except Exception as exc:  # network problems, revoked access...
        st.error(f"Could not connect to Google: {exc}")
        st.stop()

client, calendar, account, guard_ok, guard_message, missing = st.session_state["google"]
if not guard_ok:
    st.error(guard_message)
    st.stop()
st.success(guard_message)
if missing:
    st.warning("You did not grant every permission: " + ", ".join(missing) +
               ". Run connect_gmail.bat again and tick all boxes.")


def label_names() -> dict:
    """{label id: name}, cached until labels change."""
    if "label_names" not in st.session_state:
        st.session_state["label_names"] = {v: k for k, v in client.label_map().items()}
    return st.session_state["label_names"]


# ---------------- 1. read ----------------
st.header("01 · Read and analyse emails")
with st.form("fetch"):
    query = st.text_input("Which emails? (Gmail search syntax, exactly like the Gmail search box)",
                          config.DEFAULT_GMAIL_QUERY,
                          help="Examples: `in:inbox is:unread`, `newer_than:3d`, `from:someone@example.com`, "
                               "`label:\"SmartInbox Test Data\"`")
    max_n = st.slider("Maximum number of emails", 10, 200, config.DEFAULT_GMAIL_MAX_RESULTS, step=10)
    fetch = st.form_submit_button("Fetch & analyse", type="primary")
if fetch:
    try:
        with st.spinner("Reading emails from Gmail (read-only step)..."):
            n = services.fetch_gmail(conn, ui.current_model(), client, query, max_n)
        st.success(f"Analysed {n} emails. Choose **Gmail test account** in the sidebar of the Inbox, "
                   "Review Queue and Timeline pages to browse them.")
        st.session_state["source"] = "gmail"
    except Exception as exc:
        st.error(f"Gmail returned an error: {exc}")

inbox = database.load_inbox(conn, "gmail")
if inbox.empty:
    st.info("No Gmail emails analysed yet. Tip: run load_test_emails.bat to put synthetic emails "
            "into the test inbox first.")
    st.stop()
now = datetime.now()
st.caption(f"{len(inbox)} Gmail emails are stored on this computer (only subject, sender, text and "
           "SmartInbox's decisions).")

# ---------------- 2. labels ----------------
st.header("02 · Label the emails in Gmail")
st.markdown("Preview of the changes. Due labels (`Due/Overdue`, `Due/Today`, `Due/Upcoming`) depend on "
            "the time, so applying again later moves emails between them.")
try:
    plan = labeler.build_label_plan(inbox, now, label_names())
except Exception as exc:
    st.error(f"Could not read your Gmail labels: {exc}")
    plan = []
if not plan:
    st.success("All SmartInbox labels in Gmail are up to date.")
else:
    st.dataframe(labeler.plan_to_frame(plan), hide_index=True, height=260)
    typed = st.text_input(f"To apply these {len(plan)} changes, type the test account address", key="confirm_labels")
    if st.button("Apply labels in Gmail", type="primary", disabled=typed.strip().lower() != account):
        current = {r["email_id"]: labeler.split_label_ids(r["gmail_label_ids"])
                   for r in inbox.to_dict("records")}
        try:
            with st.spinner("Updating labels..."):
                summary = labeler.apply_label_plan(client, plan, current, dry_run=False)
            rows = inbox.set_index("email_id")
            for p in plan:
                desired = labeler.desired_labels(rows.loc[p.email_id].to_dict(), now)
                database.set_labels_applied(conn, p.email_id, desired, summary["new_label_ids"].get(p.email_id))
            st.session_state.pop("label_names", None)
            st.success(f"Updated {summary['emails']} emails using {summary['api_calls']} Gmail call(s). "
                       "Look for the SmartInbox labels in Gmail's left-hand menu.")
        except Exception as exc:
            st.error(f"Gmail returned an error: {exc}")

# ---------------- 3. calendar ----------------
st.header("03 · Put reply-by deadlines in Google Calendar")
if CALENDAR_SCOPE in missing:
    st.warning("Calendar permission was not granted. Run connect_gmail.bat again and tick the Calendar box.")
else:
    c1, c2 = st.columns(2)
    prios = c1.multiselect("Priorities to schedule", config.PRIORITIES, default=["High", "Medium"])
    limit = c2.number_input("Maximum events in one go", 1, config.MAX_CALENDAR_EVENTS_PER_RUN,
                            min(10, config.MAX_CALENDAR_EVENTS_PER_RUN))
    events = calendar_client.plan_events(inbox, now, tuple(prios), int(limit))
    if not events:
        st.success("No open emails with a deadline in these priorities.")
    else:
        st.dataframe(calendar_client.plan_to_frame(events), hide_index=True)
        st.caption("Overdue items are placed at the next half hour. Events have a 30-minute pop-up reminder, "
                   "no guests, and show you as 'free'.")
        typed_cal = st.text_input(f"To create/update these {len(events)} events, type the test account address",
                                  key="confirm_calendar")
        if st.button("Add to Google Calendar", type="primary", disabled=typed_cal.strip().lower() != account):
            try:
                with st.spinner("Creating events..."):
                    created = calendar_client.apply_event_plan(calendar, events, inbox, account, dry_run=False)
                for eid, event_id in created.items():
                    database.set_calendar_event(conn, eid, event_id)
                st.success(f"Done: {len(created)} events are in the test account's Google Calendar.")
            except Exception as exc:
                st.error(f"Google Calendar returned an error: {exc}")

# ---------------- 4. local data ----------------
st.header("04 · Local data")
if st.button("Forget the fetched Gmail emails on this computer"):
    database.delete_source(conn, "gmail")
    st.session_state["source"] = "synthetic"
    st.success("Removed from SmartInbox's local database. Nothing was changed in Gmail.")
    st.rerun()
