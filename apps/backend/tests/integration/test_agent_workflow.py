from uuid import uuid4

import pytest

from nexus.agent.service import run_agent
from nexus.auth.scope import OwnerScope


@pytest.mark.asyncio
async def test_empty_corpus_abstains(session):
    scope = OwnerScope(uuid4(), uuid4())
    result = await run_agent(session, scope, "What does the unavailable source say?")
    assert result["status"] == "insufficient_evidence"
    assert result["retry_count"] <= 2
    assert result["citations"] == []
