"""Priority scoring: High / Medium / Low.

A transparent points system. Each signal found in the email adds (or
removes) points; the total is compared with two thresholds from config.py.
The list of signals is returned too, so the app can show *why*.
"""

from __future__ import annotations

import re

from smartinbox import config
from smartinbox.text_utils import clean_subject, is_noreply

_F = re.IGNORECASE
SIGNALS = {
    "urgent_words": (re.compile(r"\b(urgent|urgently|asap|as soon as possible|immediately|critical|"
                                r"right away|top priority)\b", _F), "urgent wording"),
    "deadline_soon": (re.compile(r"\b(today|tonight|end of (the )?day|eod|cob|close of business|"
                                 r"within \d{1,2} hours|tomorrow)\b", _F), "deadline today/tomorrow"),
    "escalation": (re.compile(r"\b(disappointed|unacceptable|escalat\w*|complain\w*|unhappy|"
                              r"frustrat\w*|third time|threatening|serious concerns)\b", _F),
                   "complaint or escalation"),
    "overdue": (re.compile(r"\b(overdue|past due|final (reminder|notice)|second notice|unpaid|"
                           r"outstanding balance)\b", _F), "overdue / final notice"),
    "emergency": (re.compile(r"\b(hospital|emergency|accident|a&e|ambulance)\b", _F),
                  "personal emergency"),
    "security_alert": (re.compile(r"\b(unusual (transaction|activity|sign-?in)|suspicious|fraud|"
                                  r"new device|security alert)\b", _F), "security alert"),
    "casual_tone": (re.compile(r"\b(coffee|lunch|dinner|catch-?up|pub|drinks|party)\b", _F),
                    "casual / social"),
    "auto_reply": (re.compile(r"(has (accepted|declined) this invitation|out of (the )?office|"
                              r"automatic reply|annual leave until|auto-?reply)", _F),
                   "automatic reply"),
}


def score_priority(subject: str, body: str, sender_email: str, category: str, action: str,
                   vips: set[str] | None = None) -> tuple[str, int, list[str]]:
    """Return (priority label, score 0-100, list of reasons)."""
    w = config.PRIORITY_WEIGHTS
    vips = vips if vips is not None else config.vip_senders()
    text = f"{clean_subject(subject)}\n{body or ''}"
    score, reasons = 0, []

    def add(key: str, label: str) -> None:
        nonlocal score
        score += w[key]
        reasons.append(f"{w[key]:+d} {label}")

    needs_response = action in config.ACTIONS_NEEDING_RESPONSE
    if needs_response:
        add("needs_response", f"needs a response ({action})")
    for key, (pattern, label) in SIGNALS.items():
        if pattern.search(text):
            add(key, label)
    if needs_response and (sender_email or "").lower() in vips:
        add("vip_sender", "VIP sender")
    if category == "Personal":
        add("personal_category", "personal email")
    if is_noreply(sender_email):
        add("noreply_sender", "automated sender")
    if category == "Promotions":
        add("promotions_category", "promotion (always Low)")

    if score >= config.PRIORITY_HIGH_THRESHOLD:
        label = "High"
    elif score >= config.PRIORITY_MEDIUM_THRESHOLD:
        label = "Medium"
    else:
        label = "Low"
    return label, max(0, min(100, score)), reasons
