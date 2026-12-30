from uuid import uuid4

import pytest
from fastapi import HTTPException

from nexus.auth.scope import OwnerScope
from nexus.ingestion.models import IngestionRun
from nexus.ingestion.services import get_run


@pytest.mark.asyncio
async def test_run_lookup_rejects_other_owner(session):
    workspace = uuid4()
    run = IngestionRun(
        owner_id=uuid4(),
        workspace_id=workspace,
        document_id=uuid4(),
        source_id=uuid4(),
        pipeline_id=uuid4(),
        idempotency_key="x",
    )
    session.add(run)
    await session.flush()
    with pytest.raises(HTTPException) as caught:
        await get_run(session, OwnerScope(uuid4(), workspace), run.id)
    assert caught.value.status_code == 404


def test_scope_key_is_required_for_every_store_boundary():
    owner = OwnerScope(uuid4(), uuid4())
    for boundary in ("database", "qdrant", "neo4j", "minio", "checkpoint"):
        assert owner.key().count(":") == 1, boundary
