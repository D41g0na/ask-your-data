import uuid

from backend.ingestion.chunking import split_text_into_chunks
from backend.ingestion.models import ExtractedPage, ExtractionMethod
from backend.text.script import Script


def make_page(
    page_number: int,
    text: str,
    language: str = "fr",
    script: Script = Script.LATIN,
) -> ExtractedPage:
    return ExtractedPage(
        page_number=page_number,
        text=text,
        language=language,
        script=script,
        method=ExtractionMethod.NATIVE,
    )


def test_split_text_into_chunks():
    document_id = str(uuid.uuid4())
    pages = [
        make_page(1, "Le machine learning utilise des données pour apprendre."),
        make_page(2, "L'apprentissage automatique se base sur des datasets."),
        make_page(3, "Paris est la capitale de la France."),
    ]

    chunks = split_text_into_chunks(
        document_id=document_id, pages=pages, chunk_size=500, chunk_overlap=100
    )

    assert isinstance(chunks, list)
    assert len(chunks) == 3

    first_chunk = chunks[0]

    assert first_chunk["language"] == "fr"
    assert first_chunk["document_id"] == document_id
    assert first_chunk["chunk_index"] == 0
    assert first_chunk["page_start"] == 1
    assert first_chunk["page_end"] == 1
    assert "machine learning" in first_chunk["content"]

    assert "chunk_id" in first_chunk


def test_split_japanese_ends_on_sentence():
    sentence = "私たちはジェンダー不平等をなくしたいと考えています。"
    page = make_page(1, sentence * 30, language="ja", script=Script.CJK)

    chunks = split_text_into_chunks(str(uuid.uuid4()), [page])

    assert len(chunks) > 1
    assert all(chunk["content"].endswith("。") for chunk in chunks)
    assert all(chunk["language"] == "ja" for chunk in chunks)
