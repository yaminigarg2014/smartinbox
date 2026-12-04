"""Shared Streamlit helpers used by every page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from smartinbox import config, database, services
from smartinbox.classifier import train_default_model

# Priority shown as a three-dot level marker (plain text, not emoji), so it never relies on colour alone.
PRIORITY_ICON = {"High": "●●●", "Medium": "●●○", "Low": "●○○"}
PRIORITY_TEXT_COLOUR = {"High": "#B42318", "Medium": "#9A5B00", "Low": "#56615B"}  # 4.5:1+ on white


@st.cache_resource(show_spinner="Training the model on the synthetic training emails...")
def get_model():
    """Trained once per app start (takes a few seconds), then reused."""
    return train_default_model()


@st.cache_resource(show_spinner="Measuring the model on the test and challenge emails...")
def get_evaluation():
    """Model check results (synthetic test + challenge sets), computed once per app start."""
    from smartinbox import evaluate
    return evaluate.run_evaluation(include_cv=False)


def current_model():
    """The model for NEW analyses: the retrained one if a person adopted it on the Review Queue page."""
    adopted = st.session_state.get("adopted_model")
    return adopted if adopted is not None else get_model()


@st.cache_resource(show_spinner="Testing the model on emails with typos added...")
def get_typo_test():
    """Accuracy as typos are added (synthetic test and challenge sets), computed once per app start."""
    from smartinbox import learning
    data = pd.read_csv(config.SYNTHETIC_CSV)
    return {"test": learning.typo_stress_test(get_model(), data[data["split"] == "test"]),
            "challenge": learning.typo_stress_test(get_model(), pd.read_csv(config.CHALLENGE_CSV))}


def percent_table(df: pd.DataFrame, skip: tuple[str, ...] = ()):
    """Show every numeric column as a percentage (one decimal)."""
    cols = [c for c in df.columns if c not in skip and pd.api.types.is_float_dtype(df[c])]
    return df.style.format({c: "{:.1%}" for c in cols}, na_rep="n/a")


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
        st.caption("Synthetic demo data: every email, person and company here is fictional.")


def label_chip(priority: str) -> str:
    return f"{PRIORITY_ICON.get(priority, '')} {priority}".strip()


def colour_priorities(table: pd.DataFrame, column: str = "Priority"):
    """Pandas Styler that tints the priority column (High red, Medium amber, Low grey)."""
    def tint(value):
        level = str(value).split()[-1] if value else ""
        return f"color: {PRIORITY_TEXT_COLOUR[level]}; font-weight: 600" if level in PRIORITY_TEXT_COLOUR else ""
    return table.style.map(tint, subset=[column])


def reply_box(email: dict, now, key: str) -> None:
    """Template reply draft, plus an optional 'Draft with AI' button (OpenRouter)."""
    from smartinbox import ai_reply
    from smartinbox.reply_suggester import suggest_reply

    ai_key = f"ai_draft_{key}"
    draft = st.session_state.get(ai_key)
    if draft is not None:
        st.text_area("AI reply draft (edit before sending from your own email program)",
                     draft.text, height=220, key=f"{ai_key}_text")
        (st.success if draft.source == "ai" else st.warning)(draft.note)
        with st.expander("Template draft (no AI)"):
            st.text(suggest_reply(email, now=now))
    else:
        st.text_area("Suggested reply (template draft: edit before sending from your own email program)",
                     suggest_reply(email, now=now), height=200, key=f"template_{key}")

    if email.get("action") in ("Information only", "No action"):
        return
    if not ai_reply.is_enabled():
        st.caption("AI-written drafts are available when you run SmartInbox on your laptop with an "
                   "OpenRouter key in `.env` (see README, section 'AI reply drafts').")
        return
    if st.button("Draft with AI", key=f"ai_btn_{key}",
                 help="Sends this one email's sender, subject and text to OpenRouter's AI model. "
                      "Use only with synthetic or Gmail TEST-account emails."):
        with st.spinner("Asking the AI model (free models can take up to a minute)..."):
            st.session_state[ai_key] = ai_reply.ai_draft(email, now=now)
        st.rerun()
    st.caption("Clicking sends only this email to OpenRouter. Nothing is ever sent to the sender. "
               "Free AI models may keep what they receive, so use synthetic or test-account emails only.")
