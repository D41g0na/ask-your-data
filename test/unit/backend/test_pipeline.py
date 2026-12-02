import uuid
from unittest.mock import patch

from backend.ingestion.pipeline import index_document


@patch("backend.ingestion.pipeline.split_text_into_chunks")
@patch("backend.ingestion.pipeline.insert_document")
@patch("backend.ingestion.pipeline.insert_chunks")
@patch("backend.ingestion.pipeline.embed_chunks")
@patch("backend.ingestion.pipeline.get_connection")
@patch("backend.ingestion.pipeline.extract_document")
def test_index_document(
    mock_extract,
    mock_get_connection,
    mock_embed_chunks,
    mock_insert_chunks,
    mock_insert_document,
    mock_split,
):
    conn = mock_get_connection.return_value.__enter__.return_value
    document_id = str(uuid.uuid4())
    language_hint = "ja"
    file_path = "test_extract.pdf"
    filename = "document.pdf"
    metadata = {"author": "John Doe", "pages": 10}

    mock_extract.return_value = [{"page": 1, "text": "Texte extrait"}]

    mock_insert_chunks.return_value = 1

    mock_split.return_value = [
        {
            "chunk_id": "chunk_1",
            "document_id": document_id,
            "chunk_index": 0,
            "page_start": 1,
            "page_end": 1,
            "content": "Premier chunk",
            "language": "fr",
        }
    ]

    mock_embed_chunks.return_value = [
        {"chunk_id": "chunk_1", "content": "Premier chunk", "embedding": [0.1, 0.2]}
    ]

    result = index_document(document_id, filename, file_path, metadata, language_hint)

    assert result == 1

    mock_extract.assert_called_once_with(file_path, language_hint)
    mock_split.assert_called_once_with(
        document_id,
        mock_extract.return_value,
    )

    mock_insert_document.assert_called_once_with(
        conn, document_id, filename, str(file_path), metadata
    )

    mock_embed_chunks.assert_called_once_with(mock_split.return_value)

    mock_insert_chunks.assert_called_once_with(conn, mock_embed_chunks.return_value)
