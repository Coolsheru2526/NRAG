from uuid import UUID

from sqlalchemy import JSON, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from nexus.database.base import Base, TimestampMixin, UUIDMixin


class ParentChunk(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "parent_chunks"

    owner_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    document_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    run_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    publication_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    stable_id: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    structure_path: Mapped[list] = mapped_column(JSON, default=list)
    context: Mapped[str] = mapped_column(Text, nullable=False)
    block_ids: Mapped[list] = mapped_column(JSON, default=list)
    location_range: Mapped[dict] = mapped_column(JSON, default=dict)
    pipeline_version: Mapped[str] = mapped_column(String(180), nullable=False)


class ChildChunk(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "child_chunks"

    owner_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    workspace_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    document_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    run_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    publication_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    parent_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    stable_id: Mapped[str] = mapped_column(String(180), unique=True, nullable=False)
    source_id: Mapped[UUID] = mapped_column(Uuid, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    parent_context: Mapped[str] = mapped_column(Text, nullable=False)
    content_hash: Mapped[str] = mapped_column(String(80), nullable=False)
    source_block_ids: Mapped[list] = mapped_column(JSON, default=list)
    location: Mapped[dict] = mapped_column(JSON, default=dict)
    permission_scope: Mapped[str] = mapped_column(String(160), nullable=False)
    embedding_fingerprint: Mapped[str] = mapped_column(String(180), nullable=False)
