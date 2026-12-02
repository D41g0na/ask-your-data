import logging
from pathlib import Path

from backend.database.connection import get_connection
from backend.database.repository_chunks import insert_chunks
from backend.database.repository_document import insert_document
from backend.ingestion.chunking import split_text_into_chunks
from backend.ingestion.embedding import embed_chunks
from backend.ingestion.extraction.orchestrator import extract_document

logger = logging.getLogger(__name__)


def index_document(
    document_id: str,
    filename: str,
    file_path: str | Path,
    metadata: dict,
    language_hint: str | None = None,
) -> int:
    """Extraction and indexing of a PDF document into database."""

    logger.info("Indexing document_id=%s from %s", document_id, file_path)

    pages = extract_document(file_path, language_hint)
    chunks = split_text_into_chunks(document_id, pages)
    chunks = embed_chunks(chunks)

    with get_connection() as conn:
        insert_document(conn, document_id, filename, str(file_path), metadata)
        inserted = insert_chunks(conn, chunks)

    logger.info("Indexed document_id=%s: %s chunks inserted", document_id, inserted)

    return inserted
