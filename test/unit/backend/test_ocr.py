import pymupdf
import pytest

from backend.config import get_ingestion_settings
from backend.ingestion.extraction.ocr import (
    extract_ocr,
    resolve_ocr_languages,
    to_tesseract_languages,
)

settings = get_ingestion_settings()

requires_tesseract = pytest.mark.skipif(
    settings.tessdata_dir is None, reason="INGESTION_TESSDATA_DIR is not configured"
)


@pytest.mark.parametrize(
    ("hint", "default_languages", "expected"),
    [
        (None, ["en", "ja", "fr"], ["en", "ja", "fr"]),
        ("ja", ["en", "ja", "fr"], ["ja", "en"]),
        ("en", ["en", "ja", "fr"], ["en"]),
        ("fr", ["en", "ja", "fr"], ["fr", "en"]),
    ],
    ids=[
        "no_hint",
        "japanese_language_hint",
        "english_language_hint",
        "french_language_hint",
    ],
)
def test_ocr_language(hint, default_languages, expected):

    assert resolve_ocr_languages(hint, default_languages) == expected


@pytest.mark.parametrize(
    ("languages", "expected"),
    [
        (["ja", "en"], "jpn+eng"),
        (["ja"], "jpn"),
    ],
    ids=["two_language", "one_language"],
)
def test_tesseract_languages(languages, expected):

    assert to_tesseract_languages(languages) == expected


@pytest.mark.parametrize(
    "languages",
    [
        pytest.param(["xx"], id="unknown_language"),
        pytest.param(["ja", "xx"], id="known_then_unknown"),
    ],
)
def test_to_tesseract_laguages_unkown_language_raises(languages):
    with pytest.raises(KeyError):
        to_tesseract_languages(languages)


def make_scanned_pdf(path, text, fontname):
    source = pymupdf.open()
    page = source.new_page()
    page.insert_text((72, 100), text, fontname=fontname, fontsize=36)
    pixmap = page.get_pixmap(dpi=300)
    source.close()

    scanned = pymupdf.open()
    scanned_page = scanned.new_page()
    scanned_page.insert_image(scanned_page.rect, pixmap=pixmap)
    scanned.save(path)
    scanned.close()


@requires_tesseract
@pytest.mark.parametrize(
    ("text", "fontname", "languages"),
    [
        pytest.param("Hello OCR test", "helv", ["en"], id="english"),
        pytest.param("日本語のテスト", "japan", ["ja"], id="japanese"),
    ],
)
def test_extract_ocr_reads_scanned_page(tmp_path, text, fontname, languages):
    pdf_path = tmp_path / "scanned.pdf"
    make_scanned_pdf(pdf_path, text, fontname)

    with pymupdf.open(pdf_path) as doc:
        page = doc[0]
        assert page.get_text().strip() == ""

        result = extract_ocr(page, languages, settings.ocr_dpi, settings.tessdata_dir)

    assert "".join(result.split()) == "".join(text.split())
