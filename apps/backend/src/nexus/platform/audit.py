from uuid import UUID

from sqlalchemy import JSON, String, Uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from nexus.database.base import Base, TimestampMixin, UUIDMixin
from nexus.platform.observability import redact


class AuditEvent(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "audit_events"

    actor_id: Mapped[UUID | None] = mapped_column(Uuid, nullable=True)
    workspace_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(120), nullable=False)
    target_type: Mapped[str] = mapped_column(String(80), nullable=False)
    target_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    outcome: Mapped[str] = mapped_column(String(24), nullable=False)
    reason_code: Mapped[str | None] = mapped_column(String(80), nullable=True)
    safe_context: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    trace_id: Mapped[str | None] = mapped_column(String(80), nullable=True)


async def audit(
    session: AsyncSession,
    *,
    actor_id: UUID | None,
    workspace_id: UUID,
    action: str,
    target_type: str,
    target_id: UUID | str | None,
    outcome: str,
    trace_id: str | None = None,
    reason_code: str | None = None,
    context: dict | None = None,
) -> AuditEvent:
    event = AuditEvent(
        actor_id=actor_id,
        workspace_id=workspace_id,
        action=action,
        target_type=target_type,
        target_id=str(target_id) if target_id else None,
        outcome=outcome,
        reason_code=reason_code,
        safe_context=redact(context or {}),
        trace_id=trace_id,
    )
    session.add(event)
    return event
