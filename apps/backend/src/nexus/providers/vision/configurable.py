import httpx

from nexus.platform.config import get_settings
from nexus.providers.models import TextResult


class ConfigurableVisionProvider:
    async def describe(self, content: bytes, media_type: str, context: str) -> TextResult:
        settings = get_settings()
        if not settings.vision_endpoint:
            return TextResult(
                text=f"Visual content associated with: {context[:500]}",
                provider="local",
                model="visual-placeholder",
                fingerprint="local:visual-placeholder",
            )
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                settings.vision_endpoint,
                headers={"Authorization": f"Bearer {settings.model_api_key}"},
                files={"image": ("source", content, media_type)},
                data={"context": context},
            )
            response.raise_for_status()
            data = response.json()
        return TextResult(
            text=str(data.get("description", "")),
            provider="http-vlm",
            model=data.get("model", "configured"),
            fingerprint=data.get("fingerprint", "configured-vlm"),
        )
