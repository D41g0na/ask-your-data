import logging

from backend.config import IngestionSettings
from backend.text.script import Script

logger = logging.getLogger(__name__)


def page_needs_ocr(text: str, script: Script, settings: IngestionSettings) -> bool:
    """Return True when the native text layer is too short to represent the page content."""
    char_count = len(text.strip())
    threshold = (
        settings.min_char_cjk if script == Script.CJK else settings.min_char_latin
    )

    needs_ocr = char_count < threshold

    if needs_ocr:
        logger.debug(
            "Page needs OCR: %s chars < threshold %s (script: %s)",
            char_count,
            threshold,
            script,
        )

    return needs_ocr
