import logging

from psycopg import Connection
from psycopg.types.json import Json

logger = logging.getLogger(__name__)


def insert_chunks(conn: Connection, chunks: list[dict]) -> int:
    """Insert a batch of chunks into the database in a single transaction."""

    if not chunks:
        logger.warning(
            "Insert_chunks called with an empty chunk_list - nothing inserted"
        )
        return 0

    query = """
        INSERT INTO chunks (
            chunk_id,
            document_id,
            chunk_index,
            page_start,
            page_end,
            content,
            metadata,
            language,
            embedding
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s);
    """

    values = [
        (
            c["chunk_id"],
            c["document_id"],
            c["chunk_index"],
            c["page_start"],
            c["page_end"],
            c["content"],
            Json(c.get("metadata", {})),
            c["language"],
            c["embedding"],
        )
        for c in chunks
    ]

    with conn.cursor() as cur:
        cur.executemany(query, values)
        return cur.rowcount
