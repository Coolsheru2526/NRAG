from uuid import UUID

from sqlalchemy import JSON, Boolean, Float, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from nexus.database.base import Base, TimestampMixin, UUIDMixin, VersionMixin


class GraphContribution(UUIDMixin, TimestampMixin, VersionMixin, Base):
    __tablename__ = "graph_contributions"

    owner_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    document_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    publication_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    state: Mapped[str] = mapped_column(String(32), default="staging", nullable=False)
    schema_version: Mapped[str] = mapped_column(String(40), default="graph-v1")
    extractor_version: Mapped[str] = mapped_column(String(80), default="local-extractor-v1")
    active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class EntityNode(UUIDMixin, TimestampMixin, VersionMixin, Base):
    __tablename__ = "graph_entities"

    owner_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    canonical_key: Mapped[str] = mapped_column(String(220), nullable=False, index=True)
    entity_type: Mapped[str] = mapped_column(String(40), nullable=False)
    name: Mapped[str] = mapped_column(String(240), nullable=False)
    aliases: Mapped[list] = mapped_column(JSON, default=list)
    resolution_version: Mapped[str] = mapped_column(String(40), default="resolution-v1")
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class RelationshipAssertion(UUIDMixin, TimestampMixin, VersionMixin, Base):
    __tablename__ = "graph_relationships"

    owner_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    contribution_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("graph_contributions.id", ondelete="CASCADE"), nullable=False
    )
    subject_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    object_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    relation_type: Mapped[str] = mapped_column(String(80), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    evidence_span: Mapped[str] = mapped_column(Text, nullable=False)
    support_chunk_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    publication_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
