import pymupdf


def extract_native(page: pymupdf.Page) -> str:
    """Return the text layer embedded in the PDF page."""
    return page.get_text()
