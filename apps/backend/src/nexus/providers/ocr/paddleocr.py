from nexus.providers.models import ProviderResult


class PaddleOcrProvider:
    async def recognize(self, content: bytes, media_type: str) -> ProviderResult:
        try:
            from paddleocr import PaddleOCR
        except ImportError as exc:
            raise RuntimeError("PaddleOCR is configured but not installed") from exc
        # The POC keeps OCR provider initialization replaceable and explicit. Image decoding
        # belongs to the modality adapter, which supplies a file path in later provider wiring.
        engine = PaddleOCR(use_angle_cls=True, lang="en", show_log=False)
        del engine, content, media_type
        return ProviderResult(
            provider="paddleocr",
            model="configured",
            fingerprint="paddleocr-configured",
        )
