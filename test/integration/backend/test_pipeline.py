import uuid
from unittest.mock import patch

import pytest

from backend.config import PROJECT_ROOT
from backend.database.connection import get_connection
from backend.ingestion.pipeline import index_document

PDF_PATH = PROJECT_ROOT / "test" / "unit" / "backend" / "test_extract.pdf"


@patch("backend.ingestion.pipeline.insert_chunks", side_effect=RuntimeError)
def test_index_document_rolls_back_when_chunks_fail(mock_insert_chunks):
    document_id = str(uuid.uuid4())

    with pytest.raises(RuntimeError):
        index_document(document_id, "test_extract.pdf", PDF_PATH, {}, "fr")

    mock_insert_chunks.assert_called_once()  # failure happened after insert_document

    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT COUNT(*) FROM documents WHERE document_id = %s", (document_id,)
        )
        assert cur.fetchone()[0] == 0
