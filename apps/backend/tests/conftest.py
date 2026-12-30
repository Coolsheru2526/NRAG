import os
from collections.abc import AsyncIterator

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "test-secret-key-at-least-16-chars")
os.environ.setdefault("APP_ENV", "test")

from nexus.database.base import Base  # noqa: E402
from nexus.main import app  # noqa: E402


@pytest_asyncio.fixture
async def engine():
    value = create_async_engine("sqlite+aiosqlite:///:memory:", future=True)
    async with value.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    yield value
    await value.dispose()


@pytest_asyncio.fixture
async def session(engine) -> AsyncIterator[AsyncSession]:
    factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with factory() as value:
        yield value


class MemorySessionStore:
    def __init__(self) -> None:
        self.sessions: dict[str, dict] = {}

    async def create(self, token, user_id, workspace_id, ttl_seconds):
        self.sessions[token] = {
            "user_id": str(user_id),
            "workspace_id": str(workspace_id),
            "expires_at": ttl_seconds,
            "security_version": 1,
        }

    async def get(self, token):
        values = self.sessions.get(token)
        if not values:
            return None
        from nexus.platform.redis import SessionData

        return SessionData(**values)

    async def revoke(self, token):
        self.sessions.pop(token, None)

    async def health(self):
        return True


@pytest_asyncio.fixture
async def client(session) -> AsyncIterator[AsyncClient]:
    async def override_session():
        yield session

    from nexus.api.dependencies.auth import get_session_store
    from nexus.database.session import get_session

    store = MemorySessionStore()
    app.dependency_overrides[get_session] = override_session
    app.dependency_overrides[get_session_store] = lambda: store
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as value:
        value.memory_session_store = store  # type: ignore[attr-defined]
        yield value
    app.dependency_overrides.clear()
