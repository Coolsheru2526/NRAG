from datetime import datetime
from uuid import UUID

from sqlalchemy import JSON, Boolean, DateTime, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from nexus.database.base import Base, TimestampMixin, UUIDMixin, VersionMixin


class MemoryPolicy(UUIDMixin, TimestampMixin, VersionMixin, Base):
    __tablename__ = "memory_policies"

    owner_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    allowed_categories: Mapped[list] = mapped_column(
        JSON, default=lambda: ["preference", "project"]
    )
    consent_required: Mapped[bool] = mapped_column(Boolean, default=True)
    retention_days: Mapped[int] = mapped_column(Integer, default=90)
    max_memories: Mapped[int] = mapped_column(Integer, default=100)


class Consent(UUIDMixin, TimestampMixin, VersionMixin, Base):
    __tablename__ = "memory_consents"

    owner_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, unique=True, index=True)
    workspace_id: Mapped[UUID] = mapped_column(Uuid, nullable=False)
    state: Mapped[str] = mapped_column(String(32), default="not_requested")
    categories: Mapped[list] = mapped_column(JSON, default=list)


class StructuredMemory(UUIDMixin, TimestampMixin, VersionMixin, Base):
    __tablename__ = "structured_memories"

    owner_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    workspace_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(40), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    source_type: Mapped[str] = mapped_column(String(80), nullable=False)
    source_reference: Mapped[str] = mapped_column(String(180), nullable=False)
    source_range: Mapped[str | None] = mapped_column(String(180), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="active", index=True)
    consent_version: Mapped[int] = mapped_column(Integer, default=1)
    policy_version: Mapped[int] = mapped_column(Integer, default=1)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ConversationSummary(UUIDMixin, TimestampMixin, VersionMixin, Base):
    __tablename__ = "conversation_summaries"

    owner_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    conversation_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    source_range: Mapped[str] = mapped_column(String(240), nullable=False)
    content_hash: Mapped[str] = mapped_column(String(80), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class CheckpointRecord(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "agent_checkpoints"

    owner_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    workspace_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    conversation_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    checkpoint_id: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    parent_checkpoint_id: Mapped[str | None] = mapped_column(String(180), nullable=True)
    state: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    state_hash: Mapped[str] = mapped_column(String(80), nullable=False)
