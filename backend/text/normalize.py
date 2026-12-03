import re
import unicodedata

import neologdn

from backend.text.script import CJK_CHARS

_MULTI_NEWLINE_RE = re.compile(r"\n{3,}")
_TRAILING_SPACES_RE = re.compile(r"[ \t]+\n")
_CJK_LINE_BREAK_RE = re.compile(rf"(?<=[{CJK_CHARS}])\n(?=[{CJK_CHARS}])")
_HYPHEN_BREAK_RE = re.compile(r"(?<=\w)-\n(?=\w)")
_SINGLE_NEWLINE_RE = re.compile(r"(?<!\n)\n(?!\n)")
_MULTI_SPACE_RE = re.compile(r"[ \t]+")


def normalize_text(text: str, language: str) -> str:
    """Normalize text based on the detected language."""
    if language == "ja":
        # Normalize Japanese text
        text = _normalize_japanese(text)
    else:
        text = _normalize_latin(text)

    return _normalize_paragraphs(text)


def _normalize_japanese(text: str) -> str:
    """Convert full-width characters and unify Japanese punctuation."""
    text = neologdn.normalize(text)
    text = _CJK_LINE_BREAK_RE.sub("", text)
    return text


def _normalize_latin(text: str) -> str:
    """Remove trailing spaces, remove hyphen break and keep line break spaces."""
    text = unicodedata.normalize("NFKC", text)
    text = _TRAILING_SPACES_RE.sub("\n", text)  # "word \n" -> "word\n" before joining
    text = _HYPHEN_BREAK_RE.sub("", text)  # "infor-\nmation" -> "information"
    text = _SINGLE_NEWLINE_RE.sub(" ", text)  # line wrap -> space, keep "\n\n"
    text = _MULTI_SPACE_RE.sub(" ", text)
    return text


def _normalize_paragraphs(text: str) -> str:
    """Remove trailing spaces and keep line break spaces."""
    text = _TRAILING_SPACES_RE.sub("\n", text)
    text = _MULTI_NEWLINE_RE.sub("\n\n", text)
    return text.strip()
