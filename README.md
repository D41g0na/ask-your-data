# ask-your-data
Ready-to-use chatbot to query your own data. You provide documents, the app indexes them (RAG) and answers your questions via an API and a simple interface.

### Prerequisites

- Python 3.12+, uv, Docker, Tesseract (languages : jpn, fra, eng)
- Tesseract/Windows: place `*.traineddata` in tessdata folder.
- Docker use `pgvector/pgvector:pg15`
- During the first use of the app, `intfloat/multilingual-e5-small` (470Mo) need to be download from HuggingFace
- `torch` is installed with `sentence-transformers`. `uv sync` will be longer

### Installation

```
uv sync
```

### Configuration

Copy `.env_example` into `.env` and `test/.env_test_example` into `test/.env_test`, then complete.


### Ingestion settings

All optional, set in `.env`.
| Variable | Default | Description |
|---|---|---|
| `INGESTION_TESSDATA_DIR` | Tesseract default | Folder containing `*.traineddata` files |
| `INGESTION_OCR_DPI` | `300` | Resolution used to render a page before OCR |
| `INGESTION_OCR_DEFAULT_LANGUAGES` | `["ja", "en", "fr"]` | OCR languages when no hint is given. **JSON list.** Allowed: `ja`, `fr`, `en` |
| `INGESTION_MIN_CHAR_LATIN` | `80` | Below this many characters, a Latin page is sent to OCR |
| `INGESTION_MIN_CHAR_CJK` | `30` | Same threshold for Japanese pages |

### Embedding settings

Optional, set in `.env`.
| Variable | Default | Description |
|---|---|---|
| `EMBEDDING_BATCH_SIZE` | `32` | size of the embedding batch |

Warning: if you need to change the embedding model, you need to change `vector(384)` with a new migration and re-index all the documents.


### Database

Run Postgres, then `alembic upgrade head` to create schema.

### Running the app

```
uv run streamlit run frontend.app
```

### Extraction Pipeline

Native text -> OCR if page contains to little text -> script detection -> language -> normalize -> chunks -> embedding ("passage: "prefix) -> single DB transaction
Supported languages : ja, fr, en

### Running the tests

#### - Unit test only - no database required
```uv run pytest test/unit```

#### - Integration tests - require the test database
```docker compose --profile test up -d --wait postgres_test```
```uv run pytest test/integration```