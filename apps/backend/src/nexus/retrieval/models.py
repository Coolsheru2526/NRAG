from pydantic import BaseModel, Field


class RetrievalCandidate(BaseModel):
    stable_chunk_id: str
    chunk_id: str
    parent_id: str
    document_id: str
    source_id: str
    publication_id: str
    text: str
    parent_context: str
    source_ref: str
    location: dict = Field(default_factory=dict)
    owner_id: str
    workspace_id: str
    signal: str
    rank: int
    score: float = 0.0
    signals: list[str] = Field(default_factory=list)


class EvidenceChunk(RetrievalCandidate):
    citation_key: str = ""
    fused_score: float = 0.0
    reranked_score: float | None = None


class RetrievalPlan(BaseModel):
    configuration_version: str = "poc-v1"
    dense_limit: int = 30
    sparse_limit: int = 30
    hyde_limit: int = 20
    expansion_limit: int = 20
    graph_enabled: bool = False
    hyde_enabled: bool = False
    expansion_enabled: bool = False
    owner_filter_fingerprint: str = ""


class RetrievalResult(BaseModel):
    evidence: list[EvidenceChunk]
    diagnostics: dict
