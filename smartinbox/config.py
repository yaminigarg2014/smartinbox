"""Central settings for SmartInbox.

Every number or keyword list that changes how the app behaves lives here,
so you can adjust the behaviour without touching the logic files.
Values marked "ASSUMPTION" are design choices, not measured facts.
"""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# File locations
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DOCS_DIR = PROJECT_ROOT / "docs"
SYNTHETIC_CSV = DATA_DIR / "synthetic_emails.csv"
CHALLENGE_CSV = DATA_DIR / "challenge_set.csv"

# Google sign-in files. Both are listed in .gitignore and must never be shared.
CREDENTIALS_FILE = PROJECT_ROOT / "credentials.json"  # downloaded from Google Cloud
TOKEN_FILE = PROJECT_ROOT / "token.json"  # created by connect_gmail.bat
ENV_FILE = PROJECT_ROOT / ".env"  # your personal settings (see .env.example)


def db_path() -> Path:
    """Location of the SQLite database file.

    Tests set SMARTINBOX_DB_PATH so they use a temporary database instead.
    """
    return Path(os.environ.get("SMARTINBOX_DB_PATH", DATA_DIR / "smartinbox.db"))


# ---------------------------------------------------------------------------
# Labels the model can assign
# ---------------------------------------------------------------------------
CATEGORIES = ["Work", "Finance", "Meetings", "Personal", "Promotions", "Customer Support"]
PRIORITIES = ["High", "Medium", "Low"]
ACTIONS = [
    "Reply required",
    "Follow-up required",
    "Meeting/scheduling action",
    "Information only",
    "No action",
]
# Actions that create a reply-by deadline on the Timeline.
ACTIONS_NEEDING_RESPONSE = {"Reply required", "Follow-up required", "Meeting/scheduling action"}

# ---------------------------------------------------------------------------
# Synthetic data
# ---------------------------------------------------------------------------
RANDOM_SEED = 42
SYNTHETIC_EMAIL_COUNT = 600
SYNTHETIC_DAYS = 14
TEST_TEMPLATE_SHARE = 0.30  # share of templates kept back for testing
# The synthetic emails are dated in the 14 days before this moment. The app
# treats this as "now" for synthetic data so the Timeline makes sense.
SYNTHETIC_NOW = datetime(2026, 12, 4, 10, 0)

# The fictional persona whose inbox the synthetic data represents.
PERSONA_NAME = "Alex Morgan"
COMPANY_DOMAIN = "meridian.example"  # ".example" domains are reserved and never real

# ---------------------------------------------------------------------------
# Sender knowledge used by the rules
# ---------------------------------------------------------------------------
# VIP senders raise priority. ASSUMPTION: chosen for the fictional persona.
# You can add your own in .env with SMARTINBOX_VIP_SENDERS=a@x.com,b@y.com
DEFAULT_VIP_SENDERS = {
    "priya.raman@meridian.example",  # CEO
    "jonas.weber@meridian.example",  # Director
    "daniel.okafor@northpeak.example",  # key client
}
PERSONAL_EMAIL_DOMAINS = {
    "gmail.com", "googlemail.com", "outlook.com", "hotmail.com", "yahoo.com",
    "icloud.com", "example.net",
}
NOREPLY_HINTS = ("noreply", "no-reply", "donotreply", "do-not-reply", "notifications", "alerts")
MARKETING_SENDER_HINTS = ("deals", "offers", "newsletter", "promo", "promos", "marketing", "news")

# ---------------------------------------------------------------------------
# Classification
# ---------------------------------------------------------------------------
# Below this confidence the email goes to the Review Queue. ASSUMPTION.
CATEGORY_CONFIDENCE_THRESHOLD = 0.40  # chosen with training-data cross-validation
ACTION_CONFIDENCE_THRESHOLD = 0.50
# Confidence reported when an action rule overrides the model. ASSUMPTION:
# a fixed value, because a rule match has no probability of its own.
RULE_ONLY_CONFIDENCE = 0.80

# ---------------------------------------------------------------------------
# Priority scoring (points are added up, then compared with the thresholds)
# ASSUMPTION: starting weights, adjusted using the training data only.
# ---------------------------------------------------------------------------
PRIORITY_WEIGHTS = {
    "needs_response": 30,  # reply, follow-up or meeting action
    "urgent_words": 30,  # "urgent", "asap", "critical"...
    "deadline_soon": 30,  # "today", "end of day", "within 24 hours"...
    "escalation": 35,  # "disappointed", "escalate", "complaint"...
    "overdue": 35,  # "overdue", "past due", "final reminder"...
    "emergency": 45,  # "hospital", "emergency"...
    "security_alert": 45,  # "unusual activity", "fraud"...
    "vip_sender": 30,
    "personal_category": -15,  # personal mail is rarely business-critical
    "casual_tone": -20,  # "coffee", "lunch", "catch-up"...
    "noreply_sender": -15,
    "auto_reply": -40,  # out-of-office and calendar auto-responses
    "promotions_category": -100,  # marketing is always Low
}
PRIORITY_HIGH_THRESHOLD = 60
PRIORITY_MEDIUM_THRESHOLD = 30

# ---------------------------------------------------------------------------
# Timeline / reply-by deadlines
# ---------------------------------------------------------------------------
# Hours allowed to respond when the email itself names no deadline. ASSUMPTION.
SLA_HOURS = {"High": 4, "Medium": 24, "Low": 72}
END_OF_DAY_HOUR = 17  # "end of day" means 17:00

# ---------------------------------------------------------------------------
# Optional AI reply drafts (OpenRouter). Off unless OPENROUTER_API_KEY is in .env.
# ---------------------------------------------------------------------------
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
AI_DEFAULT_MODEL = "google/gemma-4-26b-a4b-it:free"  # free model; change in .env
# Free models share a busy pool. OpenRouter switches to these if the main model is busy.
AI_FALLBACK_MODELS = ["google/gemma-4-31b-it:free", "nvidia/nemotron-3.5-super-vl:free"]
AI_RETRY_WAITS_SECONDS = [3, 6]  # wait and retry when the free pool is busy (429/502/503)
AI_TIMEOUT_SECONDS = 60
AI_MAX_EMAIL_CHARS = 4000  # longer emails are shortened before sending
AI_MAX_REPLY_WORDS = 160

# ---------------------------------------------------------------------------
# Gmail and Google Calendar (only used when you run the app on your laptop)
# ---------------------------------------------------------------------------
# gmail.modify = read emails and change labels (it can NOT permanently delete).
# calendar.events = create and edit events on your calendars.
# SmartInbox never requests permission to send email.
GOOGLE_SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/calendar.events",
]
LABEL_ROOT = "SmartInbox"
CALENDAR_EVENT_PREFIX = "[SmartInbox]"
CALENDAR_EVENT_MINUTES = 30
CALENDAR_REMINDER_MINUTES = 30
MAX_CALENDAR_EVENTS_PER_RUN = 25
DEFAULT_GMAIL_QUERY = "in:inbox newer_than:14d"
DEFAULT_GMAIL_MAX_RESULTS = 50


# ---------------------------------------------------------------------------
# Personal settings from the .env file
# ---------------------------------------------------------------------------
def load_env_file(path: Path = ENV_FILE) -> None:
    """Read KEY=VALUE lines from .env into environment variables.

    A tiny replacement for the python-dotenv package, so there is one less
    thing to install. Existing environment variables are never overwritten.
    """
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def get_test_account() -> str:
    """The Gmail address of your separate TEST account (lower case), or ''."""
    load_env_file()
    return os.environ.get("SMARTINBOX_TEST_ACCOUNT", "").strip().lower()


def your_name() -> str:
    """Name used to sign suggested replies."""
    load_env_file()
    return os.environ.get("SMARTINBOX_YOUR_NAME", "").strip() or PERSONA_NAME.split()[0]


def vip_senders() -> set[str]:
    """Default VIP list plus any extra addresses from .env."""
    load_env_file()
    extra = os.environ.get("SMARTINBOX_VIP_SENDERS", "")
    return DEFAULT_VIP_SENDERS | {e.strip().lower() for e in extra.split(",") if e.strip()}


def _streamlit_secret(name: str) -> str:
    """A value from Streamlit secrets (e.g. the Secrets box of Streamlit Community Cloud), or ''."""
    try:
        import streamlit as st
        return str(st.secrets.get(name, "") or "").strip()
    except Exception:  # no secrets file, or not running inside Streamlit
        return ""


def ai_settings() -> tuple[str, str]:
    """(OpenRouter API key or '', model name) from .env / environment variables.

    If OPENROUTER_API_KEY is not set at all, Streamlit secrets are checked too, so the online demo
    can use a key stored in Streamlit Community Cloud's Secrets box (never in the code).
    """
    load_env_file()
    key = os.environ.get("OPENROUTER_API_KEY")
    key = (key if key is not None else _streamlit_secret("OPENROUTER_API_KEY")).strip()
    model = (os.environ.get("SMARTINBOX_AI_MODEL", "").strip() or _streamlit_secret("SMARTINBOX_AI_MODEL")
             or AI_DEFAULT_MODEL)
    return key, model
