import re
from enum import Enum

# Character ranges only (no brackets): wrap in [...] when building a regex.
CJK_CHARS = r"\u3040-\u30FF\u4E00-\u9FFF\uFF66-\uFF9F\u3400-\u4DBF"
_CJK_RE = re.compile(f"[{CJK_CHARS}]")
_KANA_RE = re.compile(r"[\u3040-\u309F\u30A0-\u30FF\uFF66-\uFF9F]")
_LATIN_RE = re.compile(r"[A-Za-z\u00c0-\u024F\uFF21-\uFF3A\uff41-\uFF5a]")
_MIN_CJK_CHARS = 3
_CJK_RATIO_THRESHOLD = 0.15


class Script(str, Enum):
    """Enum for script types."""

    LATIN = "latin"
    CJK = "cjk"
    UNKNOWN = "unknown"


def contains_kana(text: str) -> bool:
    """Return True if the text contains hiragana or katakana."""
    return bool(_KANA_RE.search(text))


def detect_script(text: str) -> Script:
    """Detect which script the text is written in.

    Returns:
        Script.LATIN, Script.CJK or Script.UNKNOWN.
    """
    cjk = len(_CJK_RE.findall(text))
    latin = len(_LATIN_RE.findall(text))
    total = cjk + latin

    if total < _MIN_CJK_CHARS:
        return Script.UNKNOWN
    elif cjk >= _MIN_CJK_CHARS and cjk / total >= _CJK_RATIO_THRESHOLD:
        return Script.CJK

    return Script.LATIN
