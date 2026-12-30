from collections import defaultdict

from nexus.retrieval.models import EvidenceChunk, RetrievalCandidate


def reciprocal_rank_fusion(
    rankings: dict[str, list[RetrievalCandidate]], k: int = 60
) -> list[EvidenceChunk]:
    scores: dict[str, float] = defaultdict(float)
    candidates: dict[str, RetrievalCandidate] = {}
    signals: dict[str, list[str]] = defaultdict(list)
    for signal, ranking in rankings.items():
        for rank, candidate in enumerate(ranking, start=1):
            scores[candidate.stable_chunk_id] += 1.0 / (k + rank)
            candidates.setdefault(candidate.stable_chunk_id, candidate)
            signals[candidate.stable_chunk_id].append(signal)
    output = []
    for stable_id, candidate in candidates.items():
        data = candidate.model_dump()
        data.pop("signals", None)
        output.append(
            EvidenceChunk(
                **data,
                citation_key=f"cite-{stable_id[:12]}",
                fused_score=scores[stable_id],
                signals=signals[stable_id],
            )
        )
    return sorted(output, key=lambda item: (-item.fused_score, item.stable_chunk_id))


def diversify(items: list[EvidenceChunk], limit: int, per_source: int = 4) -> list[EvidenceChunk]:
    counts: dict[str, int] = defaultdict(int)
    output: list[EvidenceChunk] = []
    for item in items:
        if counts[item.document_id] >= per_source:
            continue
        counts[item.document_id] += 1
        output.append(item)
        if len(output) >= limit:
            break
    return output
