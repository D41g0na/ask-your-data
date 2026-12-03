# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]


### Added
- Database schema managed by Alembic migrations (initial revision `e90c3429c70a`)
- Dedicated PostgreSQL test database, isolated through the `test` Docker Compose profile
- PDF ingestion: text extraction and chunking
- Automatic language detection for chunks
- PostgreSQL persistence for documents and chunks
- Streamlit upload interface with metadata validation
- Connection pooling and typed configuration from environment variables
- Unit and integration test suites, run in CI GitHub Actions
- Page-by-page extraction with fallback to Tesseract OCR
- Script detection and language per page
- Normalization of the Japanese and Latin text
- Chunking that respects Japanese sentences
- Verification at startup of Tesseract data (`OcrConfigurationError`)
- Settings `IngestionSettings`
- Embeddings of chunks with `intfloat/multilingual-e5-small` (384 dimensions, normalized, prefix `passage:`)
- Vector storage pgvector: column `chunks.embedding` and HNSW cosinus index (revision `ce0cc87ebcf1`)
- Settings `EmbeddingSettings`

### Changed
- Schema creation now runs through `alembic upgrade head` instead of a Python function
- The modules are reorganized into `ingestion/extraction/` and `text/`
- Document and its chunks are inserted in one transaction
- The `repository` functions receive the connection as a parameter
- Postgres `postgres:15` -> `pgvector/pgvector:pg15` (Docker Compose and CI)
- The pipeline calculates embeddings before opening the transaction
- `vector` type is recorded on each connection in the pool

### Fixed
- The name of filed file can no longer be removed from the upload folder
- Orphaned PDFs are deleted when indexing fails
- An OCR failure (e;g. Tesseract missing) now marks the page `OCR_Failed` instead of failing the whole document

### Removed
- `backend/database/schema.py`: hard-coded table creation, replaced by Alembic migrations.
- `extracted.py`, `chunk.py`, `services/ingestion_service.py` and `loguru` dependencies.
- `faiss-cpu` dependencies, unused