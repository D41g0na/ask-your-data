from pathlib import Path

import pymupdf

from backend.constants import LANGUAGE_TO_TESSERACT

# Fallback language for tesseract
OCR_FALLBACK_LANGUAGE = "en"


def resolve_ocr_languages(
    language_hint: str | None, default_languages: list[str]
) -> list[str]:
    """Choose the OCR languages from the hint.

    Cases:
        - Language hint is None, return default language.
        - Language hint is english, return english.
        - Language hint is another language, return language hint + english.
        Sometimes words can be in english in a foreign text. We need to cover these cases.
    """
    if language_hint is None:
        return list(default_languages)
    elif language_hint == OCR_FALLBACK_LANGUAGE:
        return [OCR_FALLBACK_LANGUAGE]
    else:
        return [language_hint, OCR_FALLBACK_LANGUAGE]


class OcrConfigurationError(RuntimeError):
    """Raised when Tesseract language data is missing."""


def check_ocr_languages(languages: list[str], tessdata_dir: str | None) -> None:
    """Fail fast if a traineddata file is missing for one of the languages."""
    if tessdata_dir is None:
        return

    tessdata = Path(tessdata_dir)
    missing = [
        LANGUAGE_TO_TESSERACT[language]
        for language in languages
        if not (tessdata / f"{LANGUAGE_TO_TESSERACT[language]}.traineddata").is_file()
    ]

    if missing:
        raise OcrConfigurationError(
            f"Missing Tesseract data in {tessdata}: {', '.join(missing)}"
        )


def to_tesseract_languages(languages: list[str]) -> str:
    """Convert language codes to a Tesseract language string, e.g. "jpn+eng".

    Raises:
        KeyError: if a language is not supported.
    """
    tesseract_code = []
    for language in languages:
        code = LANGUAGE_TO_TESSERACT[language]
        tesseract_code.append(code)

    return "+".join(tesseract_code)


def extract_ocr(
    page: pymupdf.Page,
    languages: list[str],
    dpi: int,
    tessdata_dir: str | None,
) -> str:
    """Render the page as an image and return the text read by Tesseract."""
    tesseract_languages = to_tesseract_languages(languages)
    text_page = page.get_textpage_ocr(
        language=tesseract_languages, dpi=dpi, full=True, tessdata=tessdata_dir
    )

    return page.get_text(textpage=text_page)
