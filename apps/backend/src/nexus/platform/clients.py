from functools import lru_cache
from typing import Any

from nexus.platform.config import get_settings


@lru_cache
def minio_client() -> Any:
    from minio import Minio

    settings = get_settings()
    endpoint = settings.minio_endpoint.replace("http://", "").replace("https://", "")
    return Minio(
        endpoint,
        access_key=settings.minio_access_key,
        secret_key=settings.minio_secret_key,
        secure=settings.minio_endpoint.startswith("https://"),
    )


@lru_cache
def qdrant_client() -> Any:
    from qdrant_client import QdrantClient

    return QdrantClient(url=get_settings().qdrant_url)


@lru_cache
def neo4j_driver() -> Any:
    from neo4j import GraphDatabase

    settings = get_settings()
    return GraphDatabase.driver(
        settings.neo4j_uri, auth=(settings.neo4j_user, settings.neo4j_password)
    )
