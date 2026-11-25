import pytest

from backend.text.language import detect_language


@pytest.mark.parametrize(
    ("text", "hint", "expected"),
    [
        ("123", "en", "en"),
        ("私はアルメルです。", "ja", "ja"),
        ("제 이름은 아르멜이에요.", "ko", "unknown"),
        ("제 이름은 아르멜이에요.", "fr", "fr"),
    ],
    ids=[
        "fallback",
        "Japanese_language",
        "non_supported_language_korean",
        "korean_text_falls_back_to_hint",
    ],
)
def test_detect_language(text, hint, expected):

    assert detect_language(text, hint) == expected
