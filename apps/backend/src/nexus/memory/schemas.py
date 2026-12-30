from pydantic import BaseModel, Field


class MemoryItem(BaseModel):
    id: str
    category: str
    content: str
    source_type: str
    source_reference: str
    expires_at: str | None = None
    result_type: str = "memory_non_evidence"
    relevance: float = 0.0


class MemoryContext(BaseModel):
    items: list[MemoryItem] = Field(default_factory=list)
    summary: str | None = None
    non_evidence: bool = True
