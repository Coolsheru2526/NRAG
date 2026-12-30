from pydantic import BaseModel, Field


class ProviderResult(BaseModel):
    provider: str
    model: str
    version: str = "1"
    fingerprint: str
    usage_tokens: int = 0
    duration_ms: int = 0


class VectorResult(ProviderResult):
    vectors: list[list[float]] = Field(default_factory=list)


class TextResult(ProviderResult):
    text: str
