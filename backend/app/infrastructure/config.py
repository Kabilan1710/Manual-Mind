from __future__ import annotations

import sys
import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator

try:
    from pydantic_settings import BaseSettings, SettingsConfigDict
except ImportError:  # pragma: no cover - local lightweight test fallback
    from pydantic import BaseModel

    SettingsConfigDict = dict  # type: ignore[assignment]

    class BaseSettings(BaseModel):  # type: ignore[no-redef]
        def __init__(self, **data):
            env_data = {}
            for field_name in self.__class__.model_fields:
                env_name = field_name.upper()
                if env_name in os.environ:
                    value = os.environ[env_name]
                    if field_name == "debug" and value.lower() not in {
                        "1",
                        "0",
                        "true",
                        "false",
                        "yes",
                        "no",
                        "on",
                        "off",
                    }:
                        continue
                    env_data[field_name] = value
            env_data.update(data)
            super().__init__(**env_data)


BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent
AI_ENGINE_PATH = PROJECT_ROOT / "ai-engine"

if AI_ENGINE_PATH.exists() and str(AI_ENGINE_PATH) not in sys.path:
    sys.path.insert(0, str(AI_ENGINE_PATH))


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables and .env files."""

    model_config = SettingsConfigDict(
        env_file=(BACKEND_DIR / ".env", BACKEND_DIR / ".env.local"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Device Manual Chatbot"
    app_version: str = "0.2.0"
    environment: Literal["development", "staging", "production"] = "development"
    debug: bool = False
    auto_create_tables: bool = True

    database_url: str = "postgresql://postgres:postgres@localhost:5432/device_manual_chatbot"
    secret_key: str = "replace-with-a-secure-secret-key"

    openai_api_key: str = ""
    llm_provider: Literal["openai", "ollama"] = "openai"
    model_name: str = "gpt-4o-mini"
    llm_temperature: float = 0.2
    llm_timeout_seconds: float = 45.0
    llm_max_retries: int = 2
    max_prompt_chars: int = 24000
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"

    embedding_provider: Literal["sentence_transformers"] = "sentence_transformers"
    embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dimension: int = 384
    embedding_timeout_seconds: float = 60.0
    embedding_max_retries: int = 2

    vector_provider: Literal["faiss"] = "faiss"
    vector_db_path: str = "vector-storage/faiss"
    vector_index_name: str = "manual_chunks"
    vector_search_timeout_seconds: float = 10.0
    max_vector_results: int = 20

    storage_provider: Literal["local"] = "local"
    manuals_storage_path: str = "manuals-storage/raw"
    max_upload_mb: int = 100

    chunk_size: int = 1000
    chunk_overlap: int = 150
    max_chunks_per_document: int = 5000
    max_context_chunks: int = 8

    request_timeout_seconds: float = 60.0
    cors_origins: list[str] = Field(default_factory=lambda: ["*"])
    rate_limit_enabled: bool = False
    rate_limit_requests_per_minute: int = 120

    metrics_namespace: str = "device_manual_chatbot"

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    def project_path(self, value: str) -> Path:
        path = Path(value)
        if not path.is_absolute():
            path = PROJECT_ROOT / path
        return path.resolve()

    @property
    def manuals_storage_dir(self) -> Path:
        return self.project_path(self.manuals_storage_path)

    @property
    def vector_storage_dir(self) -> Path:
        return self.project_path(self.vector_db_path)

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    def ensure_directories(self) -> None:
        self.manuals_storage_dir.mkdir(parents=True, exist_ok=True)
        self.vector_storage_dir.mkdir(parents=True, exist_ok=True)

    def relative_to_project(self, path: Path) -> str:
        try:
            return str(path.resolve().relative_to(PROJECT_ROOT))
        except ValueError:
            return str(path.resolve())


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
