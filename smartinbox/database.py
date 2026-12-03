"""SQLite storage: one small file (data/smartinbox.db), no server needed.

Tables
  emails       the email itself (sender, subject, body, time, source)
  predictions  what SmartInbox decided, with reasons (plus the original
               model answer, so corrections can be compared later)
  tracking     Open/Done status, Gmail labels applied, Calendar event id
  feedback     every correction or acceptance made in the Review Queue

The "true" labels of the synthetic data are NEVER stored here, so the app
cannot accidentally show the answers.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd

from smartinbox import config
from smartinbox.scheduler import compute_due

SCHEMA = """
CREATE TABLE IF NOT EXISTS emails (
    email_id TEXT PRIMARY KEY,
    source TEXT NOT NULL,              -- 'synthetic' or 'gmail'
    thread_id TEXT,
    sender_name TEXT,
    sender_email TEXT,
    subject TEXT,
    body TEXT,
    received_at TEXT,
    split TEXT,                        -- synthetic only: train/test (not a label)
    gmail_label_ids TEXT,              -- gmail only: labels at fetch time
    imported_at TEXT
);
CREATE TABLE IF NOT EXISTS predictions (
    email_id TEXT PRIMARY KEY REFERENCES emails(email_id),
    category TEXT, category_confidence REAL, category_reason TEXT, category_source TEXT,
    ml_category TEXT, rule_category TEXT,
    action TEXT, action_confidence REAL, action_reason TEXT, action_source TEXT,
    ml_action TEXT, rule_action TEXT,
    priority TEXT, priority_score INTEGER, priority_reason TEXT,
    due_at TEXT, due_reason TEXT,
    needs_review INTEGER, review_reason TEXT,
    reviewed INTEGER DEFAULT 0,        -- 1 once a person accepted or corrected it
    model_category TEXT, model_action TEXT, model_priority TEXT,
    predicted_at TEXT
);
CREATE TABLE IF NOT EXISTS tracking (
    email_id TEXT PRIMARY KEY REFERENCES emails(email_id),
    status TEXT DEFAULT 'Open',        -- 'Open' or 'Done'
    done_at TEXT,
    calendar_event_id TEXT,
    calendar_synced_at TEXT,
    labels_applied TEXT,
    labels_applied_at TEXT
);
CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email_id TEXT,
    field TEXT,
    old_value TEXT,
    new_value TEXT,
    created_at TEXT
);
"""

PREDICTION_COLUMNS = [
    "category", "category_confidence", "category_reason", "category_source", "ml_category",
    "rule_category", "action", "action_confidence", "action_reason", "action_source", "ml_action",
    "rule_action", "priority", "priority_score", "priority_reason", "due_at", "due_reason",
    "needs_review", "review_reason",
]


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _iso(value) -> str | None:
    """Datetime/Timestamp/None -> ISO text for storage."""
    if value is None or (isinstance(value, float) and value != value) or value is pd.NaT:
        return None
    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime().isoformat(timespec="minutes")
    if isinstance(value, datetime):
        return value.isoformat(timespec="minutes")
    return str(value)


def connect(path: Path | None = None) -> sqlite3.Connection:
    """Open (and if needed create) the database."""
    path = Path(path) if path else config.db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def count_emails(conn: sqlite3.Connection, source: str) -> int:
    return conn.execute("SELECT COUNT(*) FROM emails WHERE source = ?", (source,)).fetchone()[0]


def save_analysed(conn: sqlite3.Connection, df: pd.DataFrame, source: str) -> int:
    """Insert or update analysed emails. Returns the number of rows saved.

    * Predictions a person has already reviewed are kept, not overwritten.
    * An email already marked Done stays Done; one that has since been
      replied to (is_replied = 1) becomes Done.
    """
    with conn:
        for row in df.to_dict("records"):
            eid = str(row["email_id"])
            conn.execute(
                """INSERT INTO emails (email_id, source, thread_id, sender_name, sender_email, subject,
                       body, received_at, split, gmail_label_ids, imported_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?)
                   ON CONFLICT(email_id) DO UPDATE SET gmail_label_ids = excluded.gmail_label_ids""",
                (eid, source, row.get("thread_id"), row.get("sender_name"), row.get("sender_email"),
                 row.get("subject"), row.get("body"), _iso(row.get("received_at")), row.get("split"),
                 row.get("gmail_label_ids"), _now()))

            existing = conn.execute("SELECT reviewed FROM predictions WHERE email_id = ?", (eid,)).fetchone()
            if existing is None or not existing["reviewed"]:
                values = [row.get(c) for c in PREDICTION_COLUMNS]
                values[PREDICTION_COLUMNS.index("due_at")] = _iso(row.get("due_at"))
                values[PREDICTION_COLUMNS.index("needs_review")] = int(bool(row.get("needs_review")))
                conn.execute(
                    f"""INSERT OR REPLACE INTO predictions (email_id, {', '.join(PREDICTION_COLUMNS)},
                            reviewed, model_category, model_action, model_priority, predicted_at)
                        VALUES (?, {', '.join('?' * len(PREDICTION_COLUMNS))}, 0, ?, ?, ?, ?)""",
                    [eid, *values, row.get("category"), row.get("action"), row.get("priority"), _now()])

            replied = bool(row.get("is_replied"))
            conn.execute("INSERT OR IGNORE INTO tracking (email_id, status, done_at) VALUES (?,?,?)",
                         (eid, "Done" if replied else "Open", _now() if replied else None))
            if replied:
                conn.execute("UPDATE tracking SET status='Done', done_at=COALESCE(done_at, ?) "
                             "WHERE email_id=?", (_now(), eid))
    return len(df)


def load_inbox(conn: sqlite3.Connection, source: str) -> pd.DataFrame:
    """Every email of one source, joined with its predictions and tracking."""
    df = pd.read_sql_query(
        """SELECT e.*, p.*, t.status, t.done_at, t.calendar_event_id, t.labels_applied,
                  t.labels_applied_at
           FROM emails e
           JOIN predictions p ON p.email_id = e.email_id
           LEFT JOIN tracking t ON t.email_id = e.email_id
           WHERE e.source = ?
           ORDER BY e.received_at DESC""", conn, params=(source,))
    df = df.loc[:, ~df.columns.duplicated()]
    df["received_at"] = pd.to_datetime(df["received_at"])
    df["due_at"] = pd.to_datetime(df["due_at"])
    df["needs_review"] = df["needs_review"].astype(bool)
    df["status"] = df["status"].fillna("Open")
    return df


def _log(conn: sqlite3.Connection, email_id: str, field: str, old, new) -> None:
    conn.execute("INSERT INTO feedback (email_id, field, old_value, new_value, created_at) "
                 "VALUES (?,?,?,?,?)", (email_id, field, old, new, _now()))


def accept_prediction(conn: sqlite3.Connection, email_id: str) -> None:
    """A person confirmed the model's labels are right."""
    with conn:
        conn.execute("UPDATE predictions SET reviewed=1, needs_review=0 WHERE email_id=?", (email_id,))
        _log(conn, email_id, "accepted", None, None)


def apply_correction(conn: sqlite3.Connection, email_id: str, category: str, priority: str,
                     action: str) -> list[str]:
    """Save a person's corrected labels and recompute the deadline.

    Returns the list of fields that actually changed.
    """
    row = conn.execute(
        "SELECT p.category, p.priority, p.action, e.received_at, e.subject, e.body "
        "FROM predictions p JOIN emails e ON e.email_id = p.email_id WHERE p.email_id=?",
        (email_id,)).fetchone()
    if row is None:
        raise KeyError(f"Unknown email {email_id}")
    changed = []
    with conn:
        for field, new in [("category", category), ("priority", priority), ("action", action)]:
            if row[field] != new:
                _log(conn, email_id, field, row[field], new)
                changed.append(field)
        due, due_reason = compute_due(datetime.fromisoformat(row["received_at"]), priority, action,
                                      f"{row['subject']}\n{row['body']}")
        conn.execute(
            """UPDATE predictions SET category=?, priority=?, action=?, due_at=?, due_reason=?,
                   reviewed=1, needs_review=0 WHERE email_id=?""",
            (category, priority, action, _iso(due), due_reason, email_id))
        if not changed:
            _log(conn, email_id, "accepted", None, None)
    return changed


def set_status(conn: sqlite3.Connection, email_id: str, status: str) -> None:
    """Mark an email 'Done' (handled) or 'Open' again."""
    if status not in ("Open", "Done"):
        raise ValueError("status must be 'Open' or 'Done'")
    with conn:
        conn.execute("INSERT OR IGNORE INTO tracking (email_id) VALUES (?)", (email_id,))
        conn.execute("UPDATE tracking SET status=?, done_at=? WHERE email_id=?",
                     (status, _now() if status == "Done" else None, email_id))


def set_calendar_event(conn: sqlite3.Connection, email_id: str, event_id: str) -> None:
    with conn:
        conn.execute("UPDATE tracking SET calendar_event_id=?, calendar_synced_at=? WHERE email_id=?",
                     (event_id, _now(), email_id))


def set_labels_applied(conn: sqlite3.Connection, email_id: str, labels: list[str],
                       gmail_label_ids: list[str] | None = None) -> None:
    """Remember which SmartInbox labels were applied (and the email's new Gmail label ids)."""
    with conn:
        conn.execute("UPDATE tracking SET labels_applied=?, labels_applied_at=? WHERE email_id=?",
                     ("; ".join(labels), _now(), email_id))
        if gmail_label_ids is not None:
            conn.execute("UPDATE emails SET gmail_label_ids=? WHERE email_id=?",
                         (";".join(gmail_label_ids), email_id))


def feedback_log(conn: sqlite3.Connection) -> pd.DataFrame:
    return pd.read_sql_query("SELECT * FROM feedback ORDER BY id DESC", conn)


def delete_source(conn: sqlite3.Connection, source: str) -> None:
    """Remove all LOCAL records of one source (never touches Gmail itself)."""
    with conn:
        ids = [r[0] for r in conn.execute("SELECT email_id FROM emails WHERE source=?", (source,))]
        for table in ("predictions", "tracking", "feedback"):
            conn.executemany(f"DELETE FROM {table} WHERE email_id=?", [(i,) for i in ids])
        conn.execute("DELETE FROM emails WHERE source=?", (source,))
