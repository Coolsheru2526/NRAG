import hashlib
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from nexus.auth.scope import OwnerScope
from nexus.memory.models import CheckpointRecord


async def save_checkpoint(
    session: AsyncSession, scope: OwnerScope, conversation_id: str, state: dict
) -> CheckpointRecord:
    safe_state = {
        key: value
        for key, value in state.items()
        if key
        in {
            "run_id",
            "query_type",
            "retry_count",
            "answer_retry_count",
            "groundedness_score",
            "final_status",
            "trace",
        }
    }
    record = CheckpointRecord(
        owner_id=scope.user_id,
        workspace_id=scope.workspace_id,
        conversation_id=UUID(conversation_id),
        checkpoint_id=str(state.get("run_id")),
        state=safe_state,
        state_hash=hashlib.sha256(repr(safe_state).encode()).hexdigest(),
    )
    session.add(record)
    await session.flush()
    return record


async def latest_checkpoint(
    session: AsyncSession, scope: OwnerScope, conversation_id: UUID
) -> CheckpointRecord | None:
    return await session.scalar(
        select(CheckpointRecord)
        .where(
            CheckpointRecord.owner_id == scope.user_id,
            CheckpointRecord.workspace_id == scope.workspace_id,
            CheckpointRecord.conversation_id == conversation_id,
        )
        .order_by(CheckpointRecord.created_at.desc())
        .limit(1)
    )
