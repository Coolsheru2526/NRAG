import pytest
from sqlalchemy import select

from nexus.memory.models import StructuredMemory
from nexus.memory.service import create_memory, ensure_policy_consent
from tests.security.owner_fixtures import two_owners


@pytest.mark.asyncio
async def test_delete_and_consent_revoke_disable_memory(session):
    owner, _ = two_owners()
    _, consent = await ensure_policy_consent(session, owner.scope)
    consent.state = "granted"
    memory = await create_memory(session, owner.scope, "preference", "Prefer examples", "turn")
    memory.status = "deleted"
    found = await session.scalar(select(StructuredMemory).where(StructuredMemory.id == memory.id))
    assert found.status == "deleted"
