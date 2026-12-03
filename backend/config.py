from functools import lru_cache
from pathlib import Path
from urllib.parse import quote_plus

from psycopg.conninfo import make_conninfo
from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from backend.constants import (
    EMBEDDING_DIMENSION,
    EMBEDDING_MODEL_NAME,
    LANGUAGE_TO_TESSERACT,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class DatabaseSettings(BaseSettings):
    """PostgreSQL connection settings, read from POSTGRES_* variables."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_ignore_empty=True,
        env_prefix="POSTGRES_",
        extra="ignore",
        frozen=True,
    )

    host: str
    port: int = 5432
    dbname: str = Field(validation_alias="POSTGRES_DB")
    user: str
    password: SecretStr

    @property
    def conninfo(self) -> str:
        """Return the psycopg connection string."""
        return make_conninfo(
            host=self.host,
            port=self.port,
            dbname=self.dbname,
            user=self.user,
            password=self.password.get_secret_value(),
        )

    @property
    def sqlalchemy_url(self) -> str:
        """Return a DSN SQLAlchemy for Alembic, value may contain password in clear, but never log it or print it."""
        return f"postgresql+psycopg://{quote_plus(self.user)}:{quote_plus(self.password.get_secret_value())}@{self.host}:{self.port}/{self.dbname}"


class IngestionSettings(BaseSettings):
    """PDF extraction and OCR settings, read from INGESTION_* variables."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_ignore_empty=True,
        env_prefix="INGESTION_",
        extra="ignore",
        frozen=True,
    )

    # Constants for page_quality.py
    min_char_latin: int = 80
    min_char_cjk: int = 30

    # OCR settings
    ocr_default_languages: list[str] = ["ja", "en", "fr"]
    tessdata_dir: str | None = None
    ocr_dpi: int = 300

    @field_validator("ocr_default_languages")
    @classmethod
    def _check_supported_languages(cls, value: list[str]) -> list[str]:
        """Reject OCR languages that have no Tesseract mapping."""
        unsupported = set(value) - set(LANGUAGE_TO_TESSERACT)
        if unsupported:
            raise ValueError(f"Unsupported OCR languages: {sorted(unsupported)}")

        return value


class EmbeddingSettings(BaseSettings):
    """Embedding settings, read from EMBEDDING_* variables."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_ignore_empty=True,
        env_prefix="EMBEDDING_",
        extra="ignore",
        frozen=True,
    )

    # Constant for embedding.py
    model_name: str = EMBEDDING_MODEL_NAME
    dimension: int = EMBEDDING_DIMENSION
    batch_size: int = 32


@lru_cache(maxsize=1)
def get_database_settings() -> DatabaseSettings:
    """Return the cached database settings."""
    return DatabaseSettings()  # type: ignore[call-arg]


@lru_cache(maxsize=1)
def get_ingestion_settings() -> IngestionSettings:
    """Return the cached ingestion settings."""
    return IngestionSettings()  # type: ignore[call-arg]


@lru_cache(maxsize=1)
def get_embedding_settings() -> EmbeddingSettings:
    """Return the cached embedding settings."""
    return EmbeddingSettings()
