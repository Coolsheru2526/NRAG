from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    secret_key: str = "development-only-change-me"
    database_url: str = "sqlite+aiosqlite:///./nrag1.db"
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"
    minio_endpoint: str = "http://localhost:9000"
    minio_access_key: str = "nrag1"
    minio_secret_key: str = "nrag1-secret"
    minio_bucket: str = "nrag1-sources"
    qdrant_url: str = "http://localhost:6333"
    qdrant_document_collection: str = "nrag1-documents"
    qdrant_memory_collection: str = "nrag1-memory"
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "nrag1-password"
    cors_origins: str = "http://localhost:3000"
    session_cookie_name: str = "nrag1_session"
    session_ttl_seconds: int = 28_800
    owner_email: str = "owner@example.com"
    owner_password: str = "change-me-now"
    embedding_provider: str = "local"
    embedding_model: str = "hash-384"
    generation_provider: str = "local"
    vision_provider: str = "local"
    ocr_provider: str = "paddleocr"
    transcription_provider: str = "whisper-compatible"
    reranker_provider: str = "bge-m3"
    parser_provider: str = "auto"
    generation_endpoint: str = ""
    embedding_endpoint: str = ""
    vision_endpoint: str = ""
    transcription_endpoint: str = ""
    model_api_key: str = ""
    upload_max_bytes: int = 104_857_600
    child_chunk_target_tokens: int = 700
    child_chunk_max_tokens: int = 1_200
    parent_context_max_tokens: int = 2_500
    dense_candidates: int = 30
    sparse_candidates: int = 30
    hyde_candidates: int = 20
    max_expanded_queries: int = 3
    rerank_pool: int = 80
    final_passages: int = 10
    graph_seed_entities: int = 8
    graph_depth: int = 2
    graph_path_limit: int = 50
    graph_support_limit: int = 30
    max_retrieval_retries: int = Field(default=2, ge=0, le=2)
    max_answer_retries: int = Field(default=1, ge=0, le=1)
    memory_retention_days: int = 90
    worker_retries: int = 3

    @field_validator("secret_key")
    @classmethod
    def valid_secret(cls, value: str) -> str:
        if len(value) < 16:
            raise ValueError("secret key must be at least 16 characters")
        return value

    @property
    def origins(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
