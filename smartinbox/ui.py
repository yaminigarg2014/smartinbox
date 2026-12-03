"""Shared Streamlit helpers used by every page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from smartinbox import config, database, services
from smartinbox.classifier import train_default_model

PRIORITY_ICON = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}


@st.cache_resource(show_spinner="Training the model on the synthetic training emails...")
def get_model():
    """Trained once per app start (takes a few seconds), then reused."""
    return train_default_model()


def get_conn():
    """A fresh database connection for this page run (SQLite opens instantly)."""
    return database.connect()


def ensure_synthetic_data() -> None:
    """First start only: analyse and store the 600 synthetic emails."""
    conn = get_conn()
    if database.count_emails(conn, "synthetic") == 0:
        with st.spinner("First start: analysing the 600 synthetic emails (about 10 seconds)..."):
            services.load_synthetic(conn, get_model())


def source_picker() -> str:
    """Sidebar choice between the synthetic inbox and the Gmail test account."""
    conn = get_conn()
    has_gmail = database.count_emails(conn, "gmail") > 0
    options = ["synthetic"] + (["gmail"] if has_gmail else [])
    current = st.session_state.get("source", "synthetic")
    if current not in options:
        current = "synthetic"
    choice = st.sidebar.radio("Inbox", options, index=options.index(current),
                              format_func=services.SOURCES.get, key="source_radio")
    st.session_state["source"] = choice
    if not has_gmail:
        st.sidebar.caption("Gmail emails appear here after you fetch them on the "
                           "'Gmail & Calendar' page (only when running on your laptop).")
    return choice


def now_picker(source: str):
    """For synthetic data, let the user move the simulated 'now'."""
    if source != "synthetic":
        return services.now_for(source)
    default = st.session_state.get("synthetic_now", config.SYNTHETIC_NOW)
    st.sidebar.markdown("**Simulated 'now'** (synthetic data)")
    d = st.sidebar.date_input("Date", default.date(), key="now_date")
    t = st.sidebar.time_input("Time", default.time(), key="now_time")
    now = pd.Timestamp.combine(d, t).to_pydatetime()
    st.session_state["synthetic_now"] = now
    return now


def synthetic_banner(source: str) -> None:
    if source == "synthetic":
        st.caption("📌 Synthetic demo data: every email, person and company here is fictional.")


def label_chip(priority: str) -> str:
    return f"{PRIORITY_ICON.get(priority, '')} {priority}"
