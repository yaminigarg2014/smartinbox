"""Reply-by deadlines and Timeline buckets, with a fixed clock."""

from datetime import datetime

import pytest

from smartinbox.scheduler import bucket, compute_due, find_explicit_deadline

# Wednesday 3 December 2025, 10:00
RECEIVED = datetime(2025, 12, 3, 10, 0)


@pytest.mark.parametrize("text, expected", [
    ("Please reply by end of day today.", datetime(2025, 12, 3, 17, 0)),
    ("Please confirm by EOD.", datetime(2025, 12, 3, 17, 0)),
    ("Send it before 3pm today please", datetime(2025, 12, 3, 15, 0)),
    ("Could you get back to me within 24 hours?", datetime(2025, 12, 4, 10, 0)),
    ("I need this by tomorrow morning.", datetime(2025, 12, 4, 10, 0)),
    ("Reply by tomorrow.", datetime(2025, 12, 4, 17, 0)),
    ("Please let me know by Friday.", datetime(2025, 12, 5, 17, 0)),
    ("Please let me know by Wednesday.", datetime(2025, 12, 10, 17, 0)),  # next week, not today
    ("Any time before 12 December is fine.", datetime(2025, 12, 12, 17, 0)),
    ("by 5 Jan please", datetime(2026, 1, 5, 17, 0)),  # rolls into next year
    ("Ideally by the end of the week.", datetime(2025, 12, 5, 17, 0)),
    ("Shall we meet on Thursday at 10:00?", None),  # a meeting time is not a reply deadline
    ("No rush.", None),
])
def test_explicit_deadlines(text, expected):
    assert find_explicit_deadline(text, RECEIVED)[0] == expected


def test_end_of_day_after_5pm_gives_two_hours():
    late = datetime(2025, 12, 3, 18, 30)
    assert find_explicit_deadline("Please confirm by EOD", late)[0] == datetime(2025, 12, 3, 20, 30)


def test_impossible_date_is_ignored():
    assert find_explicit_deadline("by 31 February", RECEIVED)[0] is None


def test_sla_used_when_no_deadline():
    due, reason = compute_due(RECEIVED, "High", "Reply required", "Can you check this?")
    assert due == datetime(2025, 12, 3, 14, 0) and "default" in reason
    assert compute_due(RECEIVED, "Low", "Reply required", "?")[0] == datetime(2025, 12, 6, 10, 0)


def test_no_deadline_when_no_response_needed():
    assert compute_due(RECEIVED, "High", "Information only", "due today") == (None, "no response needed")


def test_buckets():
    now = datetime(2025, 12, 3, 12, 0)
    assert bucket(datetime(2025, 12, 3, 11, 0), "Open", now) == "Overdue"
    assert bucket(datetime(2025, 12, 3, 17, 0), "Open", now) == "Due today"
    assert bucket(datetime(2025, 12, 4, 9, 0), "Open", now) == "Upcoming"
    assert bucket(datetime(2025, 12, 3, 11, 0), "Done", now) == "Done"
    assert bucket(None, "Open", now) == "No deadline"
