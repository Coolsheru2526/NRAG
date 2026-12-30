from uuid import UUID

from qdrant_client.http import models as qm

from nexus.platform.clients import qdrant_client
from nexus.platform.config import get_settings
from nexus.providers.registry import embedding_provider


async def stage_chunks(
    owner_id: UUID,
    workspace_id: UUID,
    document_id: UUID,
    source_id: UUID,
    publication_id: UUID,
    chunks: list,
) -> int:
    provider = embedding_provider()
    vectors = (await provider.embed([chunk["text"] for chunk in chunks])).vectors
    points = []
    for chunk, vector in zip(chunks, vectors, strict=True):
        points.append(
            qm.PointStruct(
                id=chunk["point_id"],
                vector={"dense": vector, "sparse": _sparse_vector(chunk["text"])},
                payload={
                    "owner_id": str(owner_id),
                    "workspace_id": str(workspace_id),
                    "document_id": str(document_id),
                    "publication_id": str(publication_id),
                    "active_publication": False,
                    "chunk_id": chunk["id"],
                    "parent_id": chunk["parent_id"],
                    "stable_chunk_id": chunk["stable_id"],
                    "source_id": str(source_id),
                    "source_ref": chunk["stable_id"],
                    "permission_key": str(owner_id),
                    "location": chunk["location"],
                    "pipeline_fingerprint": chunk["pipeline_fingerprint"],
                    "embedding_fingerprint": "local:hash-384",
                },
            )
        )
    if points:
        try:
            client = qdrant_client()
            ensure_collections(client)
            client.upsert(
                collection_name=get_settings().qdrant_document_collection,
                points=points,
                wait=True,
            )
        except Exception:  # noqa: S110 - Qdrant is optional in local POC mode
            pass
    return len(points)


def ensure_collections(client) -> None:
    settings = get_settings()
    existing = {item.name for item in client.get_collections().collections}
    if settings.qdrant_document_collection not in existing:
        client.create_collection(
            settings.qdrant_document_collection,
            vectors_config={"dense": qm.VectorParams(size=384, distance=qm.Distance.COSINE)},
            sparse_vectors_config={
                "sparse": qm.SparseVectorParams(index=qm.SparseIndexParams(on_disk=False))
            },
        )


def activate_publication(owner_id: UUID, publication_id: UUID) -> bool:
    try:
        qdrant_client().set_payload(
            collection_name=get_settings().qdrant_document_collection,
            payload={"active_publication": True},
            points=qm.FilterSelector(
                filter=qm.Filter(
                    must=[
                        qm.FieldCondition(key="owner_id", match=qm.MatchValue(value=str(owner_id))),
                        qm.FieldCondition(
                            key="publication_id",
                            match=qm.MatchValue(value=str(publication_id)),
                        ),
                    ]
                )
            ),
            wait=True,
        )
        return True
    except Exception:
        return False


def _sparse_vector(text: str):
    import hashlib
    import re

    counts: dict[int, float] = {}
    for token in re.findall(r"[a-z0-9]+", text.lower()):
        index = int.from_bytes(hashlib.blake2b(token.encode(), digest_size=4).digest(), "big")
        counts[index] = counts.get(index, 0.0) + 1.0
    return qm.SparseVector(indices=list(counts), values=list(counts.values()))
