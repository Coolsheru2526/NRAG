import hashlib
import math
import re
from collections.abc import Sequence

from nexus.providers.models import ProviderResult, TextResult, VectorResult


class LocalEmbeddingProvider:
    dimensions = 384
    model = "hash-384"

    async def embed(self, values: Sequence[str]) -> VectorResult:
        vectors = [self._embed_one(value) for value in values]
        return VectorResult(
            vectors=vectors,
            provider="local",
            model=self.model,
            fingerprint=f"local:{self.model}:{self.dimensions}",
        )

    def _embed_one(self, value: str) -> list[float]:
        vector = [0.0] * self.dimensions
        for token in re.findall(r"[a-z0-9]+", value.lower()):
            digest = hashlib.blake2b(token.encode(), digest_size=8).digest()
            index = int.from_bytes(digest[:4], "big") % self.dimensions
            vector[index] += 1.0 if int.from_bytes(digest[4:], "big") % 2 else -1.0
        norm = math.sqrt(sum(item * item for item in vector)) or 1.0
        return [item / norm for item in vector]


class LocalGenerationProvider:
    async def generate(self, prompt: str) -> TextResult:
        context_marker = "CONTEXT:\n"
        question_marker = "QUESTION:\n"
        context = prompt.split(context_marker, 1)[-1] if context_marker in prompt else prompt
        if question_marker in context:
            context = context.split(question_marker, 1)[0]
        lines = [line.strip() for line in context.splitlines() if line.strip()]
        text = " ".join(lines)[:1200] or "I do not have enough evidence."
        return TextResult(
            text=text,
            provider="local",
            model="extractive-poc",
            fingerprint="local:extractive-poc",
        )


class LocalReranker:
    async def rerank(
        self, query: str, passages: Sequence[str], limit: int
    ) -> list[tuple[int, float]]:
        query_terms = set(re.findall(r"[a-z0-9]+", query.lower()))
        scores = []
        for index, passage in enumerate(passages):
            terms = set(re.findall(r"[a-z0-9]+", passage.lower()))
            overlap = len(query_terms & terms)
            coverage = overlap / max(1, len(query_terms))
            scores.append((index, coverage))
        return sorted(scores, key=lambda item: (-item[1], item[0]))[:limit]


class DisabledEnrichmentProvider:
    async def recognize(self, content: bytes, media_type: str) -> ProviderResult:
        return ProviderResult(
            provider="disabled",
            model="not-configured",
            fingerprint="disabled",
        )
