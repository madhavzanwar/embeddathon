"""Text helpers. Rule-based only: no model, no language detection model."""
import re
import unicodedata

# \w alone splits Devanagari words at vowel signs, so include the whole block.
TOKEN = re.compile(r"[\wऀ-ॿ‌‍]+")
LANGS = {"mr": "मराठी", "hi": "हिन्दी", "en": "English"}


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFC", s or "")
    return re.sub(r"\s+", " ", s).strip()


def tokens(s: str) -> list[str]:
    return TOKEN.findall(normalize(s).lower())
