"""Action detection rules: what does this email need from me?

The rules are checked in order and the first match wins. When no rule
matches, the ML model in classifier.py decides on its own.

  1. No action       – auto-replies, receipts, marketing, short thank-yous
  2. Meeting action  – invitations and requests to find a time
  3. Follow-up       – chasers and reminders about something still pending
  4. Reply required  – direct questions and requests
  5. Information only – notices, updates and FYIs
"""

from __future__ import annotations

import re

from smartinbox.text_utils import clean_subject, is_marketing_sender, main_text

_F = re.IGNORECASE

AUTO_SUBJECT = re.compile(r"^(accepted|declined|tentative|automatic reply|auto(-|matic )?reply|"
                          r"out of (the )?office)\b", _F)
AUTO_BODY = re.compile(r"(has (accepted|declined) this invitation|out of the office until|"
                       r"on (annual )?leave until|will respond when i('|’)m back)", _F)
RECEIPT = re.compile(r"(payment (has been )?received|this email is your receipt|"
                     r"has been processed|thank you for your payment)", _F)
UNSUBSCRIBE = re.compile(r"\bunsubscribe\b", _F)
NEWSLETTER = re.compile(r"\b(newsletter|digest|briefing|edition|top stories)\b", _F)
THANKS = re.compile(r"\b(thanks|thank you|cheers|much appreciated)\b", _F)

MEETING = re.compile(
    r"\b(are you free|what times? (suit|suits|work|works)|which (day|date|time)s? (suit|suits|work|works)|"
    r"share (two or three|some|a few) (slots|times)|book (a|the) (call|meeting|room|session)|"
    r"set up (a|an) (short |quick )?(call|meeting)|reschedul\w*|move our|pick a date|"
    r"accept or decline|available for a (call|meeting)|schedule (a|an)\b|video call|"
    r"catch-up call|would \w+ at [\d:]+ work)", _F)
INVITE_SUBJECT = re.compile(r"^(invitation|updated invitation)\b", _F)

FOLLOW_UP = re.compile(
    r"\b(following up|follow(ing)? up on|just checking in|gentle (nudge|reminder)|nudge|"
    r"still (waiting|pending|need)|waiting for your|any update|haven'?t heard back|"
    r"did you (get|see)|chas(e|ed|ing)|overdue|past due|final (reminder|notice)|remains unpaid)\b", _F)

REQUEST = re.compile(
    r"\b(can you|could you|would you|please (confirm|approve|advise|send|review|refund|cancel|reply|call)|"
    r"let me know|let us know|need your (approval|input|view|sign-off|ok)|what should|"
    r"which one|do you have|are you able|any chance)\b", _F)

INFO = re.compile(
    r"\b(for your information|fyi|no (further )?action (is )?needed|no need to|now available|"
    r"is available|attached are|please find|please note|here (is|are)|here's|notes from|"
    r"has been (created|updated|cancell?ed|canceled|marked)|scheduled maintenance|"
    r"will be (closed|unavailable)|just letting you know|is now)\b", _F)


def action_rule(subject: str, body: str, sender_email: str) -> tuple[str | None, str]:
    """Return (action, reason) if a rule matches, otherwise (None, '')."""
    subj = clean_subject(subject)
    body = body or ""
    text = f"{subj}\n{body}"

    # 1. No action needed
    if AUTO_SUBJECT.search(subj) or AUTO_BODY.search(body):
        return "No action", "automatic reply or calendar response"
    if RECEIPT.search(text):
        return "No action", "payment receipt or confirmation"
    if UNSUBSCRIBE.search(body) or is_marketing_sender(sender_email):
        if NEWSLETTER.search(text):
            return "Information only", "newsletter"
        return "No action", "marketing email"
    core = main_text(body)
    if len(core) < 160 and THANKS.search(core) and "?" not in core:
        return "No action", "short thank-you message"

    # 2-5. Things that need (or do not need) a response
    if INVITE_SUBJECT.search(subj) or MEETING.search(text):
        return "Meeting/scheduling action", "asks to arrange or answer a meeting"
    if FOLLOW_UP.search(text):
        return "Follow-up required", "chases something still pending"
    if REQUEST.search(body) or "?" in body:
        return "Reply required", "asks a direct question or makes a request"
    if INFO.search(text):
        return "Information only", "a notice or update for your information"
    return None, ""
