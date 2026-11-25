import pytest

from backend.text.script import contains_kana, detect_script


@pytest.mark.parametrize(
    ("text", "expected"), [("パリでコーヒーを飲む", True), ("Hello, world!", False)]
)
def test_contains_kana(text, expected):

    assert contains_kana(text) is expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Hello, world!", "latin"),
        (
            " We want to end gender inequality, and to do this, we need everyone involved. This is the first campaign of its kind at the UN.",
            "latin",
        ),
        ("私はアルメルです。", "cjk"),
        (
            "私たちはジェンダー不平等をなくしたいと考えています。そのためには、すべての人の参加が必要です。",
            "cjk",
        ),
        ("", "unknown"),
        ("\n\n", "unknown"),
    ],
    ids=[
        "short_latin",
        "long_latin",
        "short_cjk",
        "long_cjk",
        "empty",
        "whitespace",
    ],
)
def test_detect_script(text, expected):

    assert detect_script(text) == expected
