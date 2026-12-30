import re
from collections import defaultdict
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from nexus.auth.scope import OwnerScope
from nexus.chunking.models import ChildChunk
from nexus.graph.models import EntityNode, GraphContribution, RelationshipAssertion
from nexus.ingestion.models import Publication
from nexus.retrieval.models import RetrievalCandidate


async def build_contribution(
    session: AsyncSession, scope: OwnerScope, publication_id: UUID
) -> GraphContribution:
    publication = await session.get(Publication, publication_id)
    if not publication or publication.owner_id != scope.user_id:
        raise PermissionError("publication unavailable")
    contribution = GraphContribution(
        owner_id=scope.user_id,
        document_id=publication.document_id,
        publication_id=publication.id,
    )
    session.add(contribution)
    await session.flush()

    chunks = list(
        (
            await session.scalars(
                select(ChildChunk).where(
                    ChildChunk.owner_id == scope.user_id,
                    ChildChunk.publication_id == publication.id,
                )
            )
        ).all()
    )
    seen: dict[str, EntityNode] = {}
    for chunk in chunks:
        names = _extract_names(chunk.text)
        for name in names:
            key = _normalized(name)
            node = seen.get(key)
            if node is None:
                node = await session.scalar(
                    select(EntityNode).where(
                        EntityNode.owner_id == scope.user_id,
                        EntityNode.canonical_key == key,
                    )
                )
            if node is None:
                node = EntityNode(
                    owner_id=scope.user_id,
                    canonical_key=key,
                    entity_type="Concept",
                    name=name,
                    aliases=[name],
                )
                session.add(node)
                await session.flush()
            seen[key] = node
        for subject, target in zip(names, names[1:], strict=False):
            left, right = seen[_normalized(subject)], seen[_normalized(target)]
            relation = RelationshipAssertion(
                owner_id=scope.user_id,
                contribution_id=contribution.id,
                subject_id=left.id,
                object_id=right.id,
                relation_type="RELATED_TO",
                evidence_span=chunk.text[:500],
                support_chunk_id=chunk.id,
                publication_id=publication.id,
                confidence=0.45,
            )
            session.add(relation)
    contribution.state = "active"
    contribution.active = True
    return contribution


async def graph_candidates(
    session: AsyncSession, scope: OwnerScope, query: str, limit: int = 20
) -> list[RetrievalCandidate]:
    terms = {_normalized(term) for term in re.findall(r"[A-Za-z][A-Za-z0-9_-]{2,}", query)}
    if not terms:
        return []
    nodes = list(
        (
            await session.scalars(
                select(EntityNode).where(
                    EntityNode.owner_id == scope.user_id,
                    EntityNode.canonical_key.in_(terms),
                    EntityNode.active.is_(True),
                )
            )
        ).all()
    )
    if not nodes:
        return []
    node_ids = [node.id for node in nodes]
    relations = list(
        (
            await session.scalars(
                select(RelationshipAssertion)
                .where(
                    RelationshipAssertion.owner_id == scope.user_id,
                    RelationshipAssertion.active.is_(True),
                    (
                        RelationshipAssertion.subject_id.in_(node_ids)
                        | RelationshipAssertion.object_id.in_(node_ids)
                    ),
                )
                .limit(limit)
            )
        ).all()
    )
    by_chunk: dict[UUID, list[RelationshipAssertion]] = defaultdict(list)
    for relation in relations:
        by_chunk[relation.support_chunk_id].append(relation)
    output = []
    if by_chunk:
        chunks = list(
            (
                await session.scalars(
                    select(ChildChunk).where(
                        ChildChunk.owner_id == scope.user_id,
                        ChildChunk.id.in_(list(by_chunk)),
                    )
                )
            ).all()
        )
        for index, chunk in enumerate(chunks, start=1):
            output.append(
                RetrievalCandidate(
                    stable_chunk_id=chunk.stable_id,
                    chunk_id=str(chunk.id),
                    parent_id=str(chunk.parent_id),
                    document_id=str(chunk.document_id),
                    source_id=str(chunk.source_id),
                    publication_id=str(chunk.publication_id),
                    text=chunk.text,
                    parent_context=chunk.parent_context,
                    source_ref=chunk.stable_id,
                    location=chunk.location,
                    owner_id=str(chunk.owner_id),
                    workspace_id=str(chunk.workspace_id),
                    signal="graph",
                    rank=index,
                    signals=["graph"],
                )
            )
    return output


def _extract_names(text: str) -> list[str]:
    tokens = re.findall(r"\b[A-Z][A-Za-z0-9_-]{2,}\b", text)
    unique: list[str] = []
    for token in tokens:
        if _normalized(token) not in {_normalized(item) for item in unique}:
            unique.append(token)
    return unique[:8]


def _normalized(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
