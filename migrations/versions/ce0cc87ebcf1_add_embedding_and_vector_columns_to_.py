"""add embedding and vector columns to chunks

Revision ID: ce0cc87ebcf1
Revises: e90c3429c70a
Create Date: 2026-11-26 17:18:13.279494

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "ce0cc87ebcf1"
down_revision: Union[str, Sequence[str], None] = "e90c3429c70a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add embedding and vector column to chunk"""

    op.execute("""
            CREATE EXTENSION IF NOT EXISTS vector;
        """)

    op.execute("""
            ALTER TABLE chunks ADD COLUMN embedding vector(384);
        """)

    op.execute("""
        CREATE INDEX ix_chunks_embedding_hnsw
        ON chunks
        USING hnsw (embedding vector_cosine_ops);
    """)


def downgrade() -> None:
    """Remove embedding column from chunks."""

    op.execute("DROP INDEX IF EXISTS ix_chunks_embedding_hnsw;")
    op.execute("ALTER TABLE chunks DROP COLUMN embedding;")
    op.execute("DROP EXTENSION IF EXISTS vector;")
