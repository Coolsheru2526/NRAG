from dataclasses import dataclass
from math import sqrt
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from nexus.chunking.models import ChildChunk
from nexus.ingestion.models import Publication
from nexus.providers.registry import embedding_provider


@dataclass(slots=True)
class LocalHit:
    chunk: ChildChunk
    score: float


def cosine(left: list[float], right: list[float]) -> float:
    numerator = sum(a * b for a, b in zip(left, right, strict=True))
    denominator = sqrt(sum(a * a for a in left)) * sqrt(sum(b * b for b in right))
    return numerator / denominator if denominator else 0.0


async def active_chunks(session: AsyncSession, owner_id: UUID) -> list[ChildChunk]:
    publications = (
        await session.scalars(
            select(Publication.id).where(
                Publication.owner_id == owner_id,
                Publication.active.is_(True),
            )
        )
    ).all()
    if not publications:
        return []
    return list(
        (
            await session.scalars(
                select(ChildChunk).where(
                    ChildChunk.owner_id == owner_id,
                    ChildChunk.publication_id.in_(publications),
                )
            )
        ).all()
    )


async def dense_search(
    session: AsyncSession, owner_id: UUID, query: str, limit: int
) -> list[LocalHit]:
    chunks = await active_chunks(session, owner_id)
    if not chunks:
        return []
    provider = embedding_provider()
    vectors = (await provider.embed([query, *[chunk.text for chunk in chunks]])).vectors
    query_vector, chunk_vectors = vectors[0], vectors[1:]
    return sorted(
        [
            LocalHit(chunk, cosine(query_vector, vector))
            for chunk, vector in zip(chunks, chunk_vectors, strict=True)
        ],
        key=lambda hit: (-hit.score, hit.chunk.stable_id),
    )[:limit]


async def sparse_search(
    session: AsyncSession, owner_id: UUID, query: str, limit: int
) -> list[LocalHit]:
    import re

    chunks = await active_chunks(session, owner_id)
    terms = {term for term in re.findall(r"[a-z0-9]+", query.lower()) if len(term) > 1}
    hits = []
    for chunk in chunks:
        chunk_terms = re.findall(r"[a-z0-9]+", chunk.text.lower())
        score = sum(min(chunk_terms.count(term), 3) for term in terms)
        if score:
            hits.append(LocalHit(chunk, float(score)))
    return sorted(hits, key=lambda hit: (-hit.score, hit.chunk.stable_id))[:limit]
