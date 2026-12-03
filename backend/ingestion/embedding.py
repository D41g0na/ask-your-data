import logging
from functools import lru_cache

from sentence_transformers import SentenceTransformer

from backend.config import get_embedding_settings

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    """Load the embedding model and cache it. Only the first call downloads the model."""
    settings = get_embedding_settings()

    logger.info("Loading embedding model %s", settings.model_name)

    return SentenceTransformer(settings.model_name)


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Encode texts into normalized vectors, in batches."""
    encoded_text = get_embedding_model().encode(
        texts, normalize_embeddings=True, batch_size=get_embedding_settings().batch_size
    )
    return encoded_text.tolist()


def embed_chunks(chunks: list[dict]) -> list[dict]:
    """Return a copy of each chunk with its embedding vector added."""
    if not chunks:
        return []

    logger.info("Embedding %s chunks", len(chunks))

    # e5 models expect the "passage: " prefix on documents ("query: " on questions)
    texts = ["passage: " + chunk["content"] for chunk in chunks]
    vectors = embed_texts(texts)

    return [
        {**chunk, "embedding": vector}
        for chunk, vector in zip(chunks, vectors, strict=True)
    ]
