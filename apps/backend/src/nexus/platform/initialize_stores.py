from qdrant_client.http import models as qm

from nexus.platform.clients import minio_client, neo4j_driver, qdrant_client
from nexus.platform.config import get_settings


def initialize() -> dict:
    settings = get_settings()
    results: dict[str, str] = {}
    minio = minio_client()
    if not minio.bucket_exists(settings.minio_bucket):
        minio.make_bucket(settings.minio_bucket)
    results["minio"] = "ready"

    qdrant = qdrant_client()
    existing = {item.name for item in qdrant.get_collections().collections}
    if settings.qdrant_document_collection not in existing:
        qdrant.create_collection(
            settings.qdrant_document_collection,
            vectors_config={"dense": qm.VectorParams(size=384, distance=qm.Distance.COSINE)},
            sparse_vectors_config={
                "sparse": qm.SparseVectorParams(index=qm.SparseIndexParams(on_disk=False))
            },
        )
    if settings.qdrant_memory_collection not in existing:
        qdrant.create_collection(
            settings.qdrant_memory_collection,
            vectors_config=qm.VectorParams(size=384, distance=qm.Distance.COSINE),
        )
    results["qdrant"] = "ready"

    with neo4j_driver().session() as session:
        session.run(
            "CREATE CONSTRAINT nrag_entity_unique IF NOT EXISTS "
            "FOR (e:Entity) REQUIRE (e.owner_id, e.id) IS UNIQUE"
        )
        session.run(
            "CREATE INDEX nrag_entity_owner_name IF NOT EXISTS "
            "FOR (e:Entity) ON (e.owner_id, e.canonical_key)"
        )
    results["neo4j"] = "ready"
    return results


if __name__ == "__main__":
    print(initialize())
