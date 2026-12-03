from pathlib import Path
from unittest.mock import Mock, patch

import pymupdf
import pytest

from backend.config import IngestionSettings
from backend.ingestion.extraction.orchestrator import (
    extract_document,
    extract_page_text,
)
from backend.ingestion.models import ExtractionMethod
from backend.text.language import UNKNOWN_LANGUAGE
from backend.text.script import Script

ORCHESTRATOR = "backend.ingestion.extraction.orchestrator"


@pytest.fixture
def page():
    fake_page = Mock()
    fake_page.number = 0
    return fake_page


@pytest.fixture
def settings():
    return IngestionSettings(_env_file=None)


@patch(f"{ORCHESTRATOR}.extract_ocr")
@patch(f"{ORCHESTRATOR}.page_needs_ocr", return_value=False)
@patch(f"{ORCHESTRATOR}.extract_native", return_value="native text")
def test_extract_page_text_skips_ocr(
    mock_native, mock_needs_ocr, mock_ocr, page, settings
):
    result = extract_page_text(page, ["en"], settings)

    assert result == ("native text", ExtractionMethod.NATIVE)
    mock_ocr.assert_not_called()


@patch(f"{ORCHESTRATOR}.extract_ocr", return_value="ocr text")
@patch(f"{ORCHESTRATOR}.page_needs_ocr", return_value=True)
@patch(f"{ORCHESTRATOR}.extract_native", return_value="native text")
def test_extract_page_text_uses_ocr(
    mock_native, mock_needs_ocr, mock_ocr, page, settings
):
    result = extract_page_text(page, ["en"], settings)

    assert result == ("ocr text", ExtractionMethod.OCR)
    mock_ocr.assert_called()


@patch(f"{ORCHESTRATOR}.extract_ocr", return_value="\n")
@patch(f"{ORCHESTRATOR}.page_needs_ocr", return_value=True)
@patch(f"{ORCHESTRATOR}.extract_native", return_value="native text")
def test_extract_page_txt_empty_ocr_keeps_native(
    mock_native, mock_needs_ocr, mock_ocr, page, settings
):
    result = extract_page_text(page, ["en"], settings)

    assert result == ("native text", ExtractionMethod.NATIVE)
    mock_ocr.assert_called()


@pytest.mark.parametrize(
    "error",
    [
        pymupdf.mupdf.FzErrorBase(1, "OCR failed"),
        RuntimeError("Tesseract is not installed"),
    ],
    ids=["mupdf_error", "tesseract_missing"],
)
@patch(f"{ORCHESTRATOR}.extract_ocr")
@patch(f"{ORCHESTRATOR}.page_needs_ocr", return_value=True)
@patch(f"{ORCHESTRATOR}.extract_native", return_value="native text")
def test_extract_page_text_ocr_error_keeps_native(
    mock_native, mock_needs_ocr, mock_ocr, error, page, settings
):
    mock_ocr.side_effect = error

    result = extract_page_text(page, ["en"], settings)

    assert result == ("native text", ExtractionMethod.OCR_FAILED)
    mock_ocr.assert_called_once()


def test_extract_document():
    # Test that text can be extracted from a sample PDF file
    pdf_path = Path(__file__).parent / "test_extract.pdf"
    language_hint = "fr"

    pages = extract_document(pdf_path, language_hint)

    assert [page.page_number for page in pages] == [1, 2]
    first_page = pages[0]
    assert first_page.text.startswith("Le 29 avril 1945")
    assert first_page.language == "fr"
    assert first_page.script == Script.LATIN
    assert first_page.method == ExtractionMethod.NATIVE


def test_extract_from_empty_document():
    # Test that extracting text from an empty PDF returns an empty list
    pdf_path_none = Path(__file__).parent / "test_extract_none.pdf"
    language_hint = None

    extracted_text = extract_document(pdf_path_none, language_hint)

    assert isinstance(extracted_text, list)
    assert len(extracted_text) == 0


def test_extract_document_with_non_text_content():
    # Test that extracting text from a PDF with non-text content returns an empty list
    pdf_path_number = Path(__file__).parent / "test_extract_number.pdf"
    language_hint = None

    extracted_text = extract_document(pdf_path_number, language_hint)

    assert isinstance(extracted_text, list)
    assert len(extracted_text) == 1
    assert extracted_text[0].language == UNKNOWN_LANGUAGE
