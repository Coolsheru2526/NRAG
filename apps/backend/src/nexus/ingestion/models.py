from uuid import UUID

from sqlalchemy import JSON, Boolean, ForeignKey, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from nexus.database.base import Base, TimestampMixin, UUIDMixin, VersionMixin


class SourceObject(UUIDMixin, TimestampMixin, VersionMixin, Base):
    __tablename__ = "source_objects"

    owner_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    workspace_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    document_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    object_key: Mapped[str] = mapped_column(String(500), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(300), nullable=False)
    declared_mime: Mapped[str] = mapped_column(String(160), nullable=False)
    detected_mime: Mapped[str] = mapped_column(String(160), nullable=False)
    byte_size: Mapped[int] = mapped_column(Integer, nullable=False)
    content_digest: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(32), default="stored", nullable=False)
    deletion_state: Mapped[str] = mapped_column(String(32), default="active", nullable=False)


class PipelineVersion(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "pipeline_versions"

    fingerprint: Mapped[str] = mapped_column(String(180), unique=True, nullable=False)
    parser_version: Mapped[str] = mapped_column(String(80), default="docling-local-v1")
    ocr_version: Mapped[str] = mapped_column(String(80), default="paddleocr-interface")
    vlm_version: Mapped[str] = mapped_column(String(80), default="local-vlm")
    transcription_version: Mapped[str] = mapped_column(
        String(80), default="whisper-compatible-interface"
    )
    embedding_version: Mapped[str] = mapped_column(String(80), default="hash-384")
    chunking_version: Mapped[str] = mapped_column(String(80), default="structure-v1")
    schema_version: Mapped[str] = mapped_column(String(40), default="canonical-v1")


class IngestionRun(UUIDMixin, TimestampMixin, VersionMixin, Base):
    __tablename__ = "ingestion_runs"

    owner_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    workspace_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    document_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    source_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("source_objects.id", ondelete="CASCADE"), nullable=False
    )
    pipeline_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("pipeline_versions.id"), nullable=False
    )
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False)
    state: Mapped[str] = mapped_column(String(32), default="queued", nullable=False)
    current_stage: Mapped[str] = mapped_column(String(40), default="queued", nullable=False)
    attempt: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    expected_items: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    completed_items: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    safe_error: Mapped[str | None] = mapped_column(String(240), nullable=True)
    normalized_document: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class Publication(UUIDMixin, TimestampMixin, VersionMixin, Base):
    __tablename__ = "publications"

    owner_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    document_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    run_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("ingestion_runs.id"), nullable=False)
    pipeline_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("pipeline_versions.id"), nullable=False
    )
    state: Mapped[str] = mapped_column(String(32), default="staging", nullable=False)
    expected_point_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    actual_point_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    manifest_digest: Mapped[str] = mapped_column(String(80), nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class Document(UUIDMixin, TimestampMixin, VersionMixin, Base):
    __tablename__ = "documents"

    owner_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    workspace_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    source_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("source_objects.id", ondelete="CASCADE"), nullable=False
    )
    display_name: Mapped[str] = mapped_column(String(300), nullable=False)
    active_publication_id: Mapped[UUID | None] = mapped_column(Uuid, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="processing", nullable=False)
