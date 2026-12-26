"""Mask personal identifiers before processing and before writing reports."""
from dataclasses import dataclass
import re


AADHAAR_RE = re.compile(r"(?<!\d)(?:\d{12}|\d{4}[ -]\d{4}[ -]\d{4})(?!\d)")
PHONE_RE = re.compile(r"(?<!\w)(?:\+?91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\w)")


@dataclass(frozen=True)
class Redaction:
    text: str
    has_aadhaar: bool
    has_phone: bool


def redact(text: str) -> Redaction:
    """Return masked text and flags without retaining the original value."""
    text, aadhaar_count = AADHAAR_RE.subn("[REDACTED Aadhaar]", text)
    text, phone_count = PHONE_RE.subn("[REDACTED phone]", text)
    return Redaction(text, aadhaar_count > 0, phone_count > 0)
