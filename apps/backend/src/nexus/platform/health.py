from sqlalchemy import text

from nexus.database.session import SessionFactory
from nexus.platform.clients import minio_client, neo4j_driver, qdrant_client
from nexus.platform.redis import SessionStore


async def readiness() -> dict[str, bool]:
    results: dict[str, bool] = {}
    try:
        async with SessionFactory() as session:
            await session.execute(text("SELECT 1"))
        results["postgres"] = True
    except Exception:
        results["postgres"] = False
    results["redis"] = await SessionStore().health()
    for name, probe in (
        ("minio", lambda: minio_client().bucket_exists("health-probe")),
        ("qdrant", lambda: qdrant_client().get_collections()),
        (
            "neo4j",
            lambda: neo4j_driver().verify_connectivity(),
        ),
    ):
        try:
            probe()
            results[name] = True
        except Exception:
            results[name] = False
    return results
