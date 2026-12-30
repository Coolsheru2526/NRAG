from uuid import uuid4

import pytest

from nexus.auth.scope import OwnerScope
from nexus.memory.service import create_memory, ensure_policy_consent


@pytest.mark.asyncio
async def test_memory_requires_consent_and_rejects_sensitive_values(session):
    scope = OwnerScope(uuid4(), uuid4())
    with pytest.raises(PermissionError):
        await create_memory(session, scope, "preference", "Prefer concise answers", "turn-1")
    _, consent = await ensure_policy_consent(session, scope)
    consent.state = "granted"
    with pytest.raises(ValueError):
        await create_memory(session, scope, "preference", "api_key=secret", "turn-2")
