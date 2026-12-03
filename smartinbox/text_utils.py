"""Small helpers for cleaning email text and describing the sender."""

from __future__ import annotations

import re

from smartinbox import config

_PREFIX = re.compile(r"^\s*((re|fwd?|fw)\s*:\s*)+", re.IGNORECASE)


def clean_subject(subject: str) -> str:
    """Remove 'Re:' / 'Fwd:' prefixes from a subject line."""
    return _PREFIX.sub("", subject or "").strip()


def main_text(body: str) -> str:
    """The body without its greeting line and sign-off.

    'Hi Alex,' and 'Thanks,\\nTom' are not part of the message itself; without
    this, every email signed 'Thanks' would look like a thank-you note.
    """
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body or "") if p.strip()]
    if len(paragraphs) > 1 and len(paragraphs[0]) < 30 and paragraphs[0][-1:] in ",!":
        paragraphs = paragraphs[1:]
    if len(paragraphs) > 1 and len(paragraphs[-1]) < 60:
        paragraphs = paragraphs[:-1]
    return "\n\n".join(paragraphs)


def sender_domain(sender_email: str) -> str:
    """'tom@meridian.example' -> 'meridian.example'."""
    return (sender_email or "").lower().rsplit("@", 1)[-1] if "@" in (sender_email or "") else ""


def sender_local_part(sender_email: str) -> str:
    """'tom.becker@meridian.example' -> 'tom.becker'."""
    return (sender_email or "").lower().split("@", 1)[0]


def is_noreply(sender_email: str) -> bool:
    """True for automated senders such as 'no-reply@...' or 'alerts@...'."""
    local = sender_local_part(sender_email)
    return any(hint in local for hint in config.NOREPLY_HINTS)


def is_marketing_sender(sender_email: str) -> bool:
    """True when the address itself looks like a marketing list (deals@, newsletter@ ...)."""
    words = re.split(r"[.\-_+]", sender_local_part(sender_email))
    return any(w in config.MARKETING_SENDER_HINTS for w in words)


def sender_tokens(sender_email: str) -> str:
    """Extra 'words' describing the sender, added to the text the ML model reads.

    These let the model learn things like "emails from my own company are
    often Work" without hard-coding them.
    """
    domain = sender_domain(sender_email)
    tokens = ["zzdomain_" + re.sub(r"\W", "_", domain)] if domain else []
    if domain == config.COMPANY_DOMAIN:
        tokens.append("zzsender_internal")
    if domain in config.PERSONAL_EMAIL_DOMAINS:
        tokens.append("zzsender_personal")
    if is_noreply(sender_email):
        tokens.append("zzsender_automated")
    if is_marketing_sender(sender_email):
        tokens.append("zzsender_marketing")
    return " ".join(tokens)


def model_text(subject: str, body: str, sender_email: str) -> str:
    """The single piece of text the ML model reads for one email.

    The subject is repeated because it is usually the most informative part.
    """
    subject = clean_subject(subject)
    return f"{subject} {subject} {body or ''} {sender_tokens(sender_email)}".lower()


def pretty_feature(term: str) -> str:
    """Make a model feature readable for the 'reason' shown to users."""
    if term.startswith("zzsender_"):
        return "sender is " + term.replace("zzsender_", "")
    if term.startswith("zzdomain_"):
        return "sender domain " + term.replace("zzdomain_", "").replace("_", ".")
    return f"'{term}'"
