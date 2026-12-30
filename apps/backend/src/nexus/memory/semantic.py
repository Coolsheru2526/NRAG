from qdrant_client.http import models as qm

from nexus.memory.models import StructuredMemory
from nexus.platform.clients import qdrant_client
from nexus.platform.config import get_settings
from nexus.providers.registry import embedding_provider


async def synchronize(memory: StructuredMemory) -> bool:
    vector = (await embedding_provider().embed([memory.content])).vectors[0]
    point = qm.PointStruct(
        id=str(memory.id),
        vector=vector,
        payload={
            "owner_id": str(memory.owner_id),
            "workspace_id": str(memory.workspace_id),
            "memory_id": str(memory.id),
            "memory_version": memory.version,
            "active": memory.status == "active",
            "consent_version": memory.consent_version,
            "policy_version": memory.policy_version,
            "expires_at": memory.expires_at.isoformat() if memory.expires_at else None,
            "result_type": "memory_non_evidence",
        },
    )
    try:
        qdrant = qdrant_client()
        settings = get_settings()
        existing = {item.name for item in qdrant.get_collections().collections}
        if settings.qdrant_memory_collection not in existing:
            qdrant.create_collection(
                settings.qdrant_memory_collection,
                vectors_config=qm.VectorParams(size=384, distance=qm.Distance.COSINE),
            )
        qdrant.upsert(settings.qdrant_memory_collection, [point])
        return True
    except Exception:
        return False
