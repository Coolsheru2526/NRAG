from collections.abc import Sequence
from typing import Protocol

from nexus.providers.models import ProviderResult, TextResult, VectorResult


class EmbeddingProvider(Protocol):
    async def embed(self, values: Sequence[str]) -> VectorResult: ...


class GenerationProvider(Protocol):
    async def generate(self, prompt: str) -> TextResult: ...


class OcrProvider(Protocol):
    async def recognize(self, content: bytes, media_type: str) -> ProviderResult: ...


class RerankerProvider(Protocol):
    async def rerank(
        self, query: str, passages: Sequence[str], limit: int
    ) -> list[tuple[int, float]]: ...
