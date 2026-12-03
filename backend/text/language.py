import logging

from langdetect import DetectorFactory, LangDetectException, detect

from backend.constants import LANGUAGE_TO_TESSERACT
from backend.text.script import Script, contains_kana, detect_script

DetectorFactory.seed = 0

logger = logging.getLogger(__name__)

UNKNOWN_LANGUAGE = "unknown"
SUPPORTED_LANGUAGES = frozenset(LANGUAGE_TO_TESSERACT)


def _safe_detect(text: str) -> str | None:
    """Detect the language, or return None when langdetect fails."""
    try:
        return detect(text)
    except LangDetectException:
        return None


def _fallback(language_hint: str | None) -> str:
    """Return the hint if it is supported, otherwise the unknown language."""
    if language_hint in SUPPORTED_LANGUAGES:
        logger.debug(
            "Falling back to hint %s",
            language_hint,
        )
        return language_hint

    return UNKNOWN_LANGUAGE


def detect_language(text: str, language_hint: str | None) -> str:
    """Detect the text's language and return a code language.

    Args:
        text (str): the input text to check
        language_hint (str | None): the language the user give when the document is uploaded
    Returns:
        str: "ja", "fr", "en" or UNKNOWN_LANGUAGE
    """
    script = detect_script(text)
    if script == Script.UNKNOWN:
        return _fallback(language_hint)

    if script == Script.CJK and contains_kana(text):
        return "ja"

    if script == Script.CJK:
        return _fallback(language_hint)

    detected = _safe_detect(text)
    if detected in SUPPORTED_LANGUAGES:
        return detected

    return _fallback(language_hint)
