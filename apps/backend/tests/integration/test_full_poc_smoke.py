from io import BytesIO
from uuid import UUID

import pytest
from fastapi import BackgroundTasks, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from nexus.agent.service import run_agent
from nexus.auth.scope import OwnerScope
from nexus.auth.service import ensure_owner
from nexus.ingestion.services import process_run, upload_document


@pytest.mark.asyncio
async def test_ingestion_retrieval_agent_checkpoint_path(session, monkeypatch):
    import nexus.database.session as database_session

    factory = async_sessionmaker(session.bind, expire_on_commit=False, class_=AsyncSession)
    monkeypatch.setattr(database_session, "SessionFactory", factory)
    user, workspace = await ensure_owner(session, "full@example.com", "a-very-long-full-password")
    scope = OwnerScope(user.id, workspace.id)
    upload = UploadFile(
        filename="source.txt",
        file=BytesIO(b"NRAG1 links Acme to Project Orion with a source citation."),
        headers={"content-type": "text/plain"},
    )
    result = await upload_document(session, scope, upload, BackgroundTasks(), "full-smoke")
    await session.commit()
    await process_run(UUID(result["ingestion_run_id"]), scope)
    answer = await run_agent(session, scope, "How does Acme relate to Project Orion?")
    assert answer["status"] == "answered"
    assert answer["citations"]
