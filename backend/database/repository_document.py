import logging

from psycopg import Connection
from psycopg.types.json import Json

logger = logging.getLogger(__name__)


def insert_document(
    conn: Connection, document_id: str, filename: str, file_path: str, metadata: dict
) -> int:
    """Insert a new document into the database."""

    query = """
        INSERT INTO documents (document_id, filename, file_path, metadata)
        VALUES (%s, %s, %s, %s);
    """

    with conn.cursor() as cur:
        cur.execute(query, (document_id, filename, file_path, Json(metadata)))
        return cur.rowcount
