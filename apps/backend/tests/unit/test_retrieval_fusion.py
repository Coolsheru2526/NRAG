from nexus.retrieval.fusion import reciprocal_rank_fusion
from nexus.retrieval.models import RetrievalCandidate


def candidate(chunk: str, rank: int, signal: str):
    return RetrievalCandidate(
        stable_chunk_id=chunk,
        chunk_id=chunk,
        parent_id=f"p-{chunk}",
        document_id="d1",
        source_id="s1",
        publication_id="pub1",
        text=f"text {chunk}",
        parent_context="parent",
        source_ref=chunk,
        owner_id="o1",
        workspace_id="w1",
        signal=signal,
        rank=rank,
    )


def test_rrf_deduplicates_stable_ids():
    dense = [candidate("a", 1, "dense"), candidate("b", 2, "dense")]
    sparse = [candidate("b", 1, "sparse"), candidate("a", 2, "sparse")]
    result = reciprocal_rank_fusion({"dense": dense, "sparse": sparse})
    assert len(result) == 2
    assert {item.stable_chunk_id for item in result} == {"a", "b"}
    assert all(set(item.signals) == {"dense", "sparse"} for item in result)
