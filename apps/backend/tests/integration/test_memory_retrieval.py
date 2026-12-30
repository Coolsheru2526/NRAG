import pytest

from nexus.auth.scope import OwnerScope
from nexus.memory.service import create_memory, ensure_policy_consent, retrieve_memory


@pytest.mark.asyncio
async def test_relevant_memory_is_owner_scoped(session):
    from uuid import uuid4

    first = OwnerScope(uuid4(), uuid4())
    second = OwnerScope(uuid4(), uuid4())
    _, consent = await ensure_policy_consent(session, first)
    consent.state = "granted"
    await create_memory(session, first, "preference", "Prefer concise answers", "turn-1")
    assert (await retrieve_memory(session, first, "concise answer")).items
    assert not (await retrieve_memory(session, second, "concise answer")).items
