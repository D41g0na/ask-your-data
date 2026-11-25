import pytest

from backend.config import IngestionSettings
from backend.ingestion.extraction.page_quality import page_needs_ocr


@pytest.fixture
def settings():
    return IngestionSettings(_env_file=None)


@pytest.mark.parametrize(
    ("text", "script", "expected"),
    [
        ("Hello, world!", "latin", True),
        (
            " We want to end gender inequality, and to do this, we need everyone involved. This is the first campaign of its kind at the UN.",
            "latin",
            False,
        ),
        ("私はアルメルです。", "cjk", True),
        (
            "私たちはジェンダー不平等をなくしたいと考えています。そのためには、すべての人の参加が必要です。",
            "cjk",
            False,
        ),
        ("", "unknown", True),
        ("\n\n", "unknown", True),
        ("This is an unknown text that need OCR", "unknown", True),
    ],
    ids=[
        "short_latin",
        "long_latin",
        "short_cjk",
        "long_cjk",
        "empty",
        "whitespace",
        "unknown_script",
    ],
)
def test_page_needs_ocr(text, script, settings, expected):

    assert page_needs_ocr(text, script, settings) is expected


@pytest.mark.parametrize(
    ("setting_name", "char", "script", "offset", "expected"),
    [
        pytest.param("min_char_latin", "a", "latin", 0, False),
        pytest.param("min_char_latin", "a", "latin", -1, True),
        pytest.param("min_char_cjk", "あ", "cjk", 0, False),
        pytest.param("min_char_cjk", "あ", "cjk", -1, True),
    ],
    ids=["latin_at", "latin_below", "cjk_at", "cjk_below"],
)
def test_page_needs_ocr_threshold_boundary(
    setting_name, char, script, offset, expected, settings
):
    threshold = getattr(settings, setting_name)
    below = threshold + offset
    text = char * below

    assert page_needs_ocr(text, script, settings) is expected
