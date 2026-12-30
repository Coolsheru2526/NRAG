import hashlib
from dataclasses import dataclass
from uuid import UUID

from redis.asyncio import Redis

from nexus.platform.config import get_settings


@dataclass(slots=True)
class SessionData:
    user_id: str
    workspace_id: str
    expires_at: int
    security_version: int = 1


class SessionStore:
    def __init__(self, redis: Redis | None = None) -> None:
        self.redis = redis or Redis.from_url(get_settings().redis_url, decode_responses=True)

    @staticmethod
    def token_hash(token: str) -> str:
        return hashlib.sha256(token.encode()).hexdigest()

    async def create(self, token: str, user_id: UUID, workspace_id: UUID, ttl_seconds: int) -> None:
        key = f"session:{self.token_hash(token)}"
        await self.redis.hset(  # type: ignore[misc]
            key,
            mapping={
                "user_id": str(user_id),
                "workspace_id": str(workspace_id),
                "security_version": "1",
            },
        )
        await self.redis.expire(key, ttl_seconds)

    async def get(self, token: str) -> SessionData | None:
        key = f"session:{self.token_hash(token)}"
        values = await self.redis.hgetall(key)  # type: ignore[misc]
        if not values:
            return None
        ttl = await self.redis.ttl(key)
        return SessionData(
            user_id=values["user_id"],
            workspace_id=values["workspace_id"],
            expires_at=ttl,
            security_version=int(values.get("security_version", 1)),
        )

    async def revoke(self, token: str) -> None:
        await self.redis.delete(f"session:{self.token_hash(token)}")

    async def health(self) -> bool:
        try:
            return bool(await self.redis.ping())
        except Exception:
            return False
