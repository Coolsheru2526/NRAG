from collections.abc import Sequence

import httpx

from nexus.platform.config import get_settings
from nexus.providers.local import LocalReranker


class BgeRerankerM3V2:
    async def rerank(
        self, query: str, passages: Sequence[str], limit: int
    ) -> list[tuple[int, float]]:
        settings = get_settings()
        endpoint = settings.generation_endpoint
        if not endpoint:
            return await LocalReranker().rerank(query, passages, limit)
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                endpoint,
                headers={"Authorization": f"Bearer {settings.model_api_key}"},
                json={"model": "BAAI/bge-reranker-v2-m3", "query": query, "passages": passages},
            )
            response.raise_for_status()
            scores = response.json()["scores"]
        return sorted(enumerate(scores), key=lambda item: (-item[1], item[0]))[:limit]
