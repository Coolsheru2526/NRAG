from functools import lru_cache

from nexus.platform.config import get_settings
from nexus.providers.local import (
    DisabledEnrichmentProvider,
    LocalEmbeddingProvider,
    LocalGenerationProvider,
    LocalReranker,
)
from nexus.providers.remote import HttpEmbeddingProvider, HttpGenerationProvider


@lru_cache
def embedding_provider():
    settings = get_settings()
    # Hosted adapters can be added without changing consumers; local is the safe POC default.
    if settings.embedding_provider == "local":
        return LocalEmbeddingProvider()
    return HttpEmbeddingProvider()


@lru_cache
def generation_provider():
    if get_settings().generation_provider == "local":
        return LocalGenerationProvider()
    return HttpGenerationProvider()


@lru_cache
def reranker_provider():
    return LocalReranker()


@lru_cache
def enrichment_provider():
    return DisabledEnrichmentProvider()
