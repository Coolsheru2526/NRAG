import re
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from nexus.auth.scope import OwnerScope
from nexus.memory.models import Consent, MemoryPolicy, StructuredMemory
from nexus.memory.schemas import MemoryContext, MemoryItem


async def ensure_policy_consent(
    session: AsyncSession, scope: OwnerScope
) -> tuple[MemoryPolicy, Consent]:
    policy = await session.scalar(
        select(MemoryPolicy).where(MemoryPolicy.owner_id == scope.user_id)
    )
    if not policy:
        policy = MemoryPolicy(owner_id=scope.user_id)
        session.add(policy)
    consent = await session.scalar(select(Consent).where(Consent.owner_id == scope.user_id))
    if not consent:
        consent = Consent(
            owner_id=scope.user_id,
            workspace_id=scope.workspace_id,
            state="not_requested",
        )
        session.add(consent)
    await session.flush()
    return policy, consent


async def create_memory(
    session: AsyncSession,
    scope: OwnerScope,
    category: str,
    content: str,
    source_reference: str,
) -> StructuredMemory:
    policy, consent = await ensure_policy_consent(session, scope)
    if consent.state != "granted":
        raise PermissionError("memory consent required")
    if category not in policy.allowed_categories:
        raise ValueError("memory category is not allowed")
    if _sensitive(content):
        raise ValueError("memory content is too sensitive")
    expires = datetime.now(UTC) + timedelta(days=policy.retention_days)
    memory = StructuredMemory(
        owner_id=scope.user_id,
        workspace_id=scope.workspace_id,
        category=category,
        content=content.strip()[:2000],
        source_type="user",
        source_reference=source_reference,
        consent_version=consent.version,
        policy_version=policy.version,
        expires_at=expires,
    )
    session.add(memory)
    await session.flush()
    return memory


async def retrieve_memory(
    session: AsyncSession, scope: OwnerScope, query: str, limit: int = 5
) -> MemoryContext:
    _, consent = await ensure_policy_consent(session, scope)
    if consent.state != "granted":
        return MemoryContext()
    now = datetime.now(UTC)
    rows = list(
        (
            await session.scalars(
                select(StructuredMemory).where(
                    StructuredMemory.owner_id == scope.user_id,
                    StructuredMemory.workspace_id == scope.workspace_id,
                    StructuredMemory.status == "active",
                )
            )
        ).all()
    )
    query_terms = set(re.findall(r"[a-z0-9]+", query.lower()))
    scored = []
    for row in rows:
        expiry = row.expires_at
        if expiry and isinstance(expiry, datetime):
            comparable = expiry.replace(tzinfo=UTC) if expiry.tzinfo is None else expiry
            if comparable < now:
                continue
        terms = set(re.findall(r"[a-z0-9]+", row.content.lower()))
        score = len(query_terms & terms) / max(1, len(query_terms))
        if score > 0:
            scored.append((score, row))
    scored.sort(key=lambda value: (-value[0], str(value[1].id)))
    return MemoryContext(
        items=[
            MemoryItem(
                id=str(row.id),
                category=row.category,
                content=row.content,
                source_type=row.source_type,
                source_reference=row.source_reference,
                expires_at=row.expires_at.isoformat()
                if isinstance(row.expires_at, datetime)
                else None,
                relevance=score,
            )
            for score, row in scored[:limit]
        ]
    )


def _sensitive(content: str) -> bool:
    lowered = content.lower()
    return any(
        marker in lowered
        for marker in ("password=", "api_key=", "secret=", "bearer ", "credit card", "ssn")
    )
