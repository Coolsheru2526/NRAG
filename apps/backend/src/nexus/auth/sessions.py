import secrets
from dataclasses import dataclass
from uuid import UUID

from nexus.platform.redis import SessionStore


@dataclass(frozen=True, slots=True)
class CreatedSession:
    token: str
    user_id: UUID
    workspace_id: UUID


async def create_session(
    store: SessionStore, user_id: UUID, workspace_id: UUID, ttl_seconds: int
) -> CreatedSession:
    token = secrets.token_urlsafe(32)
    await store.create(token, user_id, workspace_id, ttl_seconds)
    return CreatedSession(token=token, user_id=user_id, workspace_id=workspace_id)
