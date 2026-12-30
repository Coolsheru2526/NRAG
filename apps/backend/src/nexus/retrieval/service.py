import hashlib

from sqlalchemy.ext.asyncio import AsyncSession

from nexus.auth.scope import OwnerScope
from nexus.platform.config import get_settings
from nexus.providers.registry import generation_provider, reranker_provider
from nexus.retrieval.fusion import diversify, reciprocal_rank_fusion
from nexus.retrieval.local_index import dense_search, sparse_search
from nexus.retrieval.models import RetrievalCandidate, RetrievalPlan, RetrievalResult
from nexus.retrieval.qdrant_index import search_qdrant


async def retrieve(
    session: AsyncSession,
    scope: OwnerScope,
    query: str,
    plan: RetrievalPlan | None = None,
    graph_candidates: list[RetrievalCandidate] | None = None,
) -> RetrievalResult:
    settings = get_settings()
    plan = plan or RetrievalPlan(
        hyde_enabled=len(query.split()) >= 4,
        graph_enabled=bool(graph_candidates),
        expansion_enabled=len(query.split()) >= 6,
        owner_filter_fingerprint=hashlib.sha256(scope.key().encode()).hexdigest(),
    )
    rankings: dict[str, list[RetrievalCandidate]] = {}
    try:
        dense_hits = await search_qdrant(session, scope.user_id, query, "dense", plan.dense_limit)
        sparse_hits = await search_qdrant(
            session, scope.user_id, query, "sparse", plan.sparse_limit
        )
    except Exception:
        dense_hits = await dense_search(session, scope.user_id, query, plan.dense_limit)
        sparse_hits = await sparse_search(session, scope.user_id, query, plan.sparse_limit)
    rankings["dense"] = [
        _candidate(hit.chunk, index, "dense", hit.score) for index, hit in enumerate(dense_hits, 1)
    ]
    rankings["sparse"] = [
        _candidate(hit.chunk, index, "sparse", hit.score)
        for index, hit in enumerate(sparse_hits, 1)
    ]

    if plan.hyde_enabled:
        generated = await generation_provider().generate(
            "Write a short hypothetical answer passage for the question, "
            f"without claiming evidence:\n{query}"
        )
        try:
            hyde_hits = await search_qdrant(
                session, scope.user_id, generated.text, "dense", plan.hyde_limit
            )
        except Exception:
            hyde_hits = await dense_search(session, scope.user_id, generated.text, plan.hyde_limit)
        rankings["hyde"] = [
            _candidate(hit.chunk, index, "hyde", hit.score)
            for index, hit in enumerate(hyde_hits, 1)
        ]
    if graph_candidates and plan.graph_enabled:
        rankings["graph"] = graph_candidates

    fused = reciprocal_rank_fusion(rankings)
    rerank_limit = min(settings.rerank_pool, len(fused))
    if fused:
        reranked = await reranker_provider().rerank(
            query, [item.text for item in fused[:rerank_limit]], rerank_limit
        )
        order = [fused[index] for index, _ in reranked]
        for item, (_, score) in zip(order, reranked, strict=False):
            item.reranked_score = score
        fused = order + fused[rerank_limit:]
    evidence = diversify(fused, min(max(settings.final_passages, 8), 12))
    return RetrievalResult(
        evidence=evidence,
        diagnostics={
            "owner_filter": plan.owner_filter_fingerprint,
            "hyde_used": plan.hyde_enabled,
            "query_expansion_used": plan.expansion_enabled,
            "graph_used": bool(graph_candidates and plan.graph_enabled),
            "signal_counts": {name: len(items) for name, items in rankings.items()},
            "fused_count": len(fused),
            "final_count": len(evidence),
            "reranker": settings.reranker_provider,
        },
    )


def _candidate(chunk, rank: int, signal: str, score: float) -> RetrievalCandidate:
    return RetrievalCandidate(
        stable_chunk_id=chunk.stable_id,
        chunk_id=str(chunk.id),
        parent_id=str(chunk.parent_id),
        document_id=str(chunk.document_id),
        source_id=str(chunk.source_id),
        publication_id=str(chunk.publication_id),
        text=chunk.text,
        parent_context=chunk.parent_context,
        source_ref=chunk.stable_id,
        location=chunk.location,
        owner_id=str(chunk.owner_id),
        workspace_id=str(chunk.workspace_id),
        signal=signal,
        rank=rank,
        score=score,
    )
