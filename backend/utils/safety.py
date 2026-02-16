"""Safety checks: self-harm keywords, emergency redirect."""
import re

EMERGENCY_KEYWORDS = [
    "suicide", "kill myself", "end my life", "self harm", "hurt myself",
    "overdose", "cut myself", "want to die", "no reason to live",
]
EMERGENCY_MESSAGE = (
    "If you or someone you know is in crisis, please reach out immediately: "
    "National Suicide Prevention Lifeline (US): 988. "
    "International Association for Suicide Prevention: https://www.iasp.info/resources/Crisis_Centres/"
)


def is_emergency_content(text: str) -> bool:
    if not text:
        return False
    lower = text.lower().strip()
    for kw in EMERGENCY_KEYWORDS:
        if kw in lower:
            return True
    return False


def get_emergency_message() -> str:
    return EMERGENCY_MESSAGE
