import logging
from collections import Counter
from pathlib import Path

import pymupdf

from backend.config import IngestionSettings, get_ingestion_settings
from backend.ingestion.extraction.native import extract_native
from backend.ingestion.extraction.ocr import (
    check_ocr_languages,
    extract_ocr,
    resolve_ocr_languages,
)
from backend.ingestion.extraction.page_quality import page_needs_ocr
from backend.ingestion.models import ExtractedPage, ExtractionMethod
from backend.text.language import detect_language
from backend.text.normalize import normalize_text
from backend.text.script import detect_script

logger = logging.getLogger(__name__)


def extract_page_text(
    page: pymupdf.Page,
    ocr_languages: list[str],
    settings: IngestionSettings,
) -> tuple[str, ExtractionMethod]:
    """Determine the extraction method.

    Returns:
        Text and extraction method.
    """
    native_text = extract_native(page)
    script = detect_script(native_text)

    if not page_needs_ocr(native_text, script, settings):
        logger.debug("OCR failed page=%s languages=%s", page.number + 1, ocr_languages)
        return native_text, ExtractionMethod.NATIVE

    try:
        ocr_text = extract_ocr(
            page, ocr_languages, settings.ocr_dpi, settings.tessdata_dir
        )
    except (pymupdf.mupdf.FzErrorBase, RuntimeError):
        logger.warning(
            "OCR failed page=%s languages=%s",
            page.number + 1,
            ocr_languages,
            exc_info=True,
        )
        return native_text, ExtractionMethod.OCR_FAILED

    if not ocr_text.strip():
        return native_text, ExtractionMethod.NATIVE

    return ocr_text, ExtractionMethod.OCR


def extract_document(
    pdf_path: str | Path,
    language_hint: str | None = None,
    settings: IngestionSettings | None = None,
) -> list[ExtractedPage]:
    """Orchestrator function to extract text from a PDF document."""
    settings = settings or get_ingestion_settings()
    pages: list[ExtractedPage] = []
    skipped = 0

    ocr_languages = resolve_ocr_languages(language_hint, settings.ocr_default_languages)
    check_ocr_languages(ocr_languages, settings.tessdata_dir)

    # Open file
    with pymupdf.open(pdf_path) as doc:
        for page in doc.pages():
            text, method = extract_page_text(page, ocr_languages, settings)
            if not text.strip():  # Only append if there is text on the page
                skipped += 1
                continue

            script = detect_script(text)
            language = detect_language(text, language_hint)
            text = normalize_text(text, language)

            pages.append(
                ExtractedPage(
                    page_number=page.number + 1,
                    text=text,
                    language=language,
                    script=script,
                    method=method,
                )
            )

    logger.info(
        "Extracted %s pages from %s (%s skipped: no text)",
        len(pages),
        pdf_path,
        skipped,
        dict(Counter(p.method.value for p in pages)),
    )

    return pages
