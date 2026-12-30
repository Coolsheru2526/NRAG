from typing import Any, Literal, TypedDict

from sqlalchemy.ext.asyncio import AsyncSession

from nexus.auth.scope import OwnerScope
from nexus.memory.schemas import MemoryContext
from nexus.retrieval.models import EvidenceChunk, RetrievalPlan, RetrievalResult


class AgentState(TypedDict, total=False):
    run_id: str
    user_id: str
    workspace_id: str
    conversation_id: str
    original_question: str
    active_query: str
    rewritten_queries: list[str]
    query_type: str
    retrieval_plan: RetrievalPlan
    memory_context: MemoryContext
    retrieved_documents: list[dict[str, Any]]
    graph_context: list[dict[str, Any]]
    fused_documents: list[EvidenceChunk]
    reranked_documents: list[EvidenceChunk]
    selected_context: list[EvidenceChunk]
    generated_answer: str
    answer_claims: list[dict[str, Any]]
    citation_references: list[dict[str, Any]]
    retry_count: int
    answer_retry_count: int
    groundedness_score: float
    final_status: Literal[
        "running", "answered", "insufficient_evidence", "cancelled", "failed_safe"
    ]
    trace: list[dict[str, Any]]
    scope: OwnerScope
    session: AsyncSession
    retrieval_result: RetrievalResult
    document_sufficient: bool
    citation_valid: bool
