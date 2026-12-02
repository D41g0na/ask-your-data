from unittest.mock import patch

import numpy as np
from pytest import approx

from backend.ingestion.embedding import embed_chunks


@patch("backend.ingestion.embedding.get_embedding_model")
def test_embed_chunks_empty(mock_get_model):

    chunks = []
    result = embed_chunks(chunks)

    assert result == []
    mock_get_model.assert_not_called()


@patch("backend.ingestion.embedding.get_embedding_model")
def test_embed_chunks(mock_get_model):
    model = mock_get_model.return_value
    model.encode.return_value = np.array([[0.1, 0.2], [0.3, 0.4]])

    chunks = [
        {
            "chunk_id": "c1",
            "document_id": "doc_1",
            "chunk_index": 0,
            "page_start": 1,
            "page_end": 1,
            "content": "a",
            "language": "fr",
        },
        {
            "chunk_id": "c2",
            "document_id": "doc_1",
            "chunk_index": 1,
            "page_start": 1,
            "page_end": 1,
            "content": "b",
            "language": "fr",
        },
    ]
    result = embed_chunks(chunks)

    assert model.encode.call_args.args[0] == ["passage: a", "passage: b"]
    assert result[0]["chunk_id"] == "c1"
    assert result[0]["embedding"] == approx([0.1, 0.2])
    assert result[0]["document_id"] == "doc_1"
    assert result[0]["chunk_index"] == 0
    assert result[0]["page_start"] == 1
    assert result[0]["page_end"] == 1
    assert result[0]["language"] == "fr"

    assert result[1]["chunk_id"] == "c2"
    assert result[1]["embedding"] == approx([0.3, 0.4])

    model.encode.assert_called_once()
