from unittest.mock import Mock

from backend.database.repository_chunks import insert_chunks


def test_insert_chunks_empty():

    conn = Mock()
    assert insert_chunks(conn, []) == 0
    conn.cursor.assert_not_called()
