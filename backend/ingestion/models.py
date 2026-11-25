from dataclasses import dataclass
from enum import Enum

from backend.text.script import Script


class ExtractionMethod(str, Enum):
    """Enum for extraction methods. When OCR give empty text, page is labelled NATIVE and will be ignored in the orchestrator"""

    NATIVE = "native"
    OCR = "ocr"
    OCR_FAILED = "ocr_failed"


@dataclass(frozen=True)
class ExtractedPage:
    page_number: int
    text: str
    language: str
    script: Script
    method: ExtractionMethod
