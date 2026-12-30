import httpx

from nexus.platform.config import get_settings
from nexus.providers.models import TextResult


class WhisperCompatibleProvider:
    async def transcribe(self, content: bytes, filename: str, media_type: str) -> TextResult:
        settings = get_settings()
        if not settings.transcription_endpoint:
            raise RuntimeError("Whisper-compatible endpoint is not configured")
        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(
                settings.transcription_endpoint,
                headers={"Authorization": f"Bearer {settings.model_api_key}"},
                files={"file": (filename, content, media_type)},
            )
            response.raise_for_status()
            data = response.json()
        return TextResult(
            text=str(data.get("text", "")),
            provider="whisper-compatible",
            model=data.get("model", "configured"),
            fingerprint=data.get("fingerprint", "whisper-compatible"),
        )
