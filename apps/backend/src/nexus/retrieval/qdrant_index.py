from uuid import UUID

from qdrant_client.http import models as qm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from nexus.chunking.models import ChildChunk
from nexus.platform.clients import qdrant_client
from nexus.platform.config import get_settings
from nexus.providers.registry import embedding_provider
from nexus.retrieval.local_index import LocalHit


async def search_qdrant(
    session: AsyncSession, owner_id: UUID, query: str, mode: str, limit: int
) -> list[LocalHit]:
    vector = (await embedding_provider().embed([query])).vectors[0]
    client = qdrant_client()
    owner_filter = qm.Filter(
        must=[
            qm.FieldCondition(key="owner_id", match=qm.MatchValue(value=str(owner_id))),
            qm.FieldCondition(key="active_publication", match=qm.MatchValue(value=True)),
        ]
    )
    if mode == "dense":
        points = client.query_points(
            collection_name=get_settings().qdrant_document_collection,
            query=vector,
            using="dense",
            query_filter=owner_filter,
            limit=limit,
            with_payload=True,
        ).points
    else:
        sparse = _sparse_vector(query)
        points = client.query_points(
            collection_name=get_settings().qdrant_document_collection,
            query=sparse,
            using="sparse",
            query_filter=owner_filter,
            limit=limit,
            with_payload=True,
        ).points
    chunk_ids = [point.payload.get("chunk_id") for point in points if point.payload]
    rows = list(
        (
            await session.scalars(
                select(ChildChunk).where(
                    ChildChunk.owner_id == owner_id,
                    ChildChunk.id.in_(chunk_ids),
                )
            )
        ).all()
    )
    by_id = {str(row.id): row for row in rows}
    return [
        LocalHit(by_id[str(point.payload["chunk_id"])], float(point.score or 0))
        for point in points
        if point.payload and str(point.payload["chunk_id"]) in by_id
    ]


def _sparse_vector(text: str):
    import hashlib
    import re

    counts: dict[int, float] = {}
    for token in re.findall(r"[a-z0-9]+", text.lower()):
        key = int.from_bytes(hashlib.blake2b(token.encode(), digest_size=4).digest(), "big")
        counts[key] = counts.get(key, 0.0) + 1.0
    return qm.SparseVector(indices=list(counts), values=list(counts.values()))
