# Quickstart: Advanced Hybrid Retrieval Validation

## Prerequisites

- Feature 001 identity/RBAC services
- Feature 002 completed with Qdrant dense and sparse vectors, parent chunks, publication state,
  and permission payloads
- Qdrant and PostgreSQL running
- Configured dense/sparse encoders, optional HyDE/query expansion provider, and BGE Reranker v2
  M3 runtime
- Versioned retrieval fixture/evaluation corpus

## 1. Configure

Copy the safe environment template and select:

- Qdrant endpoint/collection and named dense/sparse vector fields
- BGE reranker model/runtime provider
- HyDE/expansion provider and budgets
- Dense 30, sparse 30, HyDE 20, rerank pool 80, and 8-12 final result defaults
- Evaluation dataset and retrieval configuration versions

No setting may disable mandatory tenant, ACL, publication, or active-state filters.

## 2. Seed Qdrant fixtures

Index fixtures for:

- Exact keyword matches and semantic paraphrases
- HyDE-beneficial vocabulary mismatch
- Parent-child passages
- Duplicates and one-source-dominant results
- Tenant and document-permission denials
- Superseded, unpublished, deleted, and malformed-permission points

Expected: every point has required payload indexes and provenance.

## 3. Run unit checks

From `apps\backend`:

```powershell
uv run pytest tests\retrieval\unit\test_planner.py
uv run pytest tests\retrieval\unit\test_rrf.py
uv run pytest tests\retrieval\unit\test_filters.py
uv run pytest tests\retrieval\unit\test_deduplication.py
uv run pytest tests\retrieval\unit\test_reranking.py
```

Expected: one-based RRF is deterministic; filters are identical across signals; HyDE is
classified as signal-only; parent/dedup/diversity rules preserve stable provenance; reranker
failure falls back to fused order.

## 4. Run Qdrant integration

```powershell
uv run pytest tests\retrieval\integration\test_qdrant_retrieval.py
```

Expected: dense and sparse searches honor the identical filter. Disabled filters, missing ACL
metadata, and stale publications fail closed.

## 5. Validate search profiles

Evaluate:

1. Dense only
2. Sparse only
3. Hybrid + RRF
4. Hybrid + multi-query
5. Hybrid + HyDE
6. Hybrid + parent expansion + BGE reranking + diversity

Expected: baseline profiles work independently; any generated signal remains absent from
evidence; final output contains 8-12 passages where enough qualified evidence exists.

## 6. Validate permissions

For each profile and each HyDE/expansion/reranking mode, query using Tenant A and documents with
Tenant B, revoked ACL, stale publication, and deleted states.

Expected: 100% exclusion before fusion and output. Changing profile, candidates, or provider
does not change authorization.

## 7. Validate quality regression

```powershell
uv run pytest tests\retrieval\regression
```

Compare recall at the final cutoff, top relevance, source diversity, p50/p95 latency, token
usage, and estimated cost. Hybrid must improve baseline recall by at least 10%, and reranking
must improve the hard-query top result by at least 10%.

## 8. Validate failure fallback

Inject failures in HyDE, expansion, sparse search, dense search, parent lookup, and reranking.

Expected:

- Optional enrichment/reranker failures use a safe original or fused ranking.
- Required base-search failure returns a controlled unavailable result.
- No generated passage becomes evidence.
- Diagnostics mark degraded states and never log raw text/secrets.

## 9. Validate provenance and limits

Verify every final passage has stable chunk, parent, document, source, publication, and
available location references; no duplicate stable ID; no content/count overrun; and
source-diversity caps hold.

## 10. Run full checks

```powershell
uv run pytest tests\retrieval
uv run ruff check
```

Security, generated-evidence, unpublished-content, and quality regression failures block
completion.
