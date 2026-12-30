from uuid import uuid4

import pytest
from sqlalchemy import select

from nexus.ingestion.models import Document, Publication


@pytest.mark.asyncio
async def test_only_active_owner_publications_are_visible(session):
    owner, workspace = uuid4(), uuid4()
    doc = Document(
        owner_id=owner,
        workspace_id=workspace,
        source_id=uuid4(),
        display_name="x",
        status="ready",
    )
    session.add(doc)
    await session.flush()
    publication = Publication(
        owner_id=owner,
        document_id=doc.id,
        run_id=uuid4(),
        pipeline_id=uuid4(),
        manifest_digest="x",
        active=True,
        state="published",
    )
    session.add(publication)
    await session.flush()
    assert publication.active
    other = Publication(
        owner_id=uuid4(),
        document_id=uuid4(),
        run_id=uuid4(),
        pipeline_id=uuid4(),
        manifest_digest="y",
        active=True,
        state="published",
    )
    session.add(other)
    found = (
        await session.scalars(
            select(Publication).where(Publication.owner_id == owner, Publication.active.is_(True))
        )
    ).all()
    assert found == [publication]
