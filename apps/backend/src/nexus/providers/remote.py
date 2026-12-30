import hashlib
from collections.abc import Sequence

import httpx

from nexus.platform.config import get_settings
from nexus.providers.local import LocalEmbeddingProvider
from nexus.providers.models import TextResult, VectorResult


class HttpGenerationProvider:
    async def generate(self, prompt: str) -> TextResult:
        settings = get_settings()
        if not settings.generation_endpoint:
            from nexus.providers.local import LocalGenerationProvider

            return await LocalGenerationProvider().generate(prompt)
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                settings.generation_endpoint,
                headers={"Authorization": f"Bearer {settings.model_api_key}"},
                json={"prompt": prompt, "max_output_chars": 4000},
            )
            response.raise_for_status()
            data = response.json()
        text = str(data.get("text", ""))
        fingerprint = hashlib.sha256(text.encode()).hexdigest()
        return TextResult(
            text=text,
            provider="http",
            model=data.get("model", "configured"),
            fingerprint=fingerprint,
            usage_tokens=int(data.get("usage_tokens", 0)),
        )


class HttpEmbeddingProvider:
    async def embed(self, values: Sequence[str]) -> VectorResult:
        settings = get_settings()
        if not settings.embedding_endpoint:
            return await LocalEmbeddingProvider().embed(values)
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                settings.embedding_endpoint,
                headers={"Authorization": f"Bearer {settings.model_api_key}"},
                json={"inputs": list(values)},
            )
            response.raise_for_status()
            data = response.json()
        return VectorResult(
            vectors=data["vectors"],
            provider="http",
            model=data.get("model", "configured"),
            fingerprint=data.get("fingerprint", "http-embedding"),
        )
