"""PII detection and blocking before storage."""
import re

# Patterns to detect and block (names, phone, address-like content)
PII_PATTERNS = [
    re.compile(r"\b\d{10,15}\b"),  # phone numbers
    re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"),  # email
    re.compile(r"\b\d{1,5}\s+\w+\s+(street|st|ave|road|rd|blvd|lane|ln|drive|dr)\b", re.I),
    re.compile(r"\b(?:my name is|i am|call me)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b", re.I),
]


def contains_pii(text: str) -> bool:
    if not text or not text.strip():
        return False
    for pattern in PII_PATTERNS:
        if pattern.search(text):
            return True
    return False


def redact_pii(text: str) -> str:
    out = text
    for pattern in PII_PATTERNS:
        out = pattern.sub("[REDACTED]", out)
    return out
