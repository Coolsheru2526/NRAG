# Quickstart: Self-Corrective Agentic RAG Validation

## Prerequisites

- Features 001-004 running with tenant auth, governed memory, hybrid retrieval, graph
  retrieval, stable source chunks, and valid citation references
- Configured model providers for classification/planning/generation/grading
- PostgreSQL, retrieval services, and optional LangGraph checkpoint store
- Versioned agent evaluation dataset

## 1. Configure

Select workflow/provider/profile versions and safe bounds:

- Maximum retrieval refinement retries: 2
- Maximum answer regeneration: 1
- Node and provider timeouts
- Recursion/step limit below unsafe paths
- HyDE and graph auto-skip rules
- Candidate/context and response limits

Users cannot configure tenant filters, citation validation, or retry safety limits upward.

## 2. Run routing tests

```powershell
uv run pytest tests\agent\unit\test_routing.py
```

Validate all routes:

- simple -> skip HyDE/graph
- exploratory -> hybrid
- multi-hop -> graph
- relevant -> answer
- insufficient + attempts left -> rewrite
- insufficient + limit reached -> final insufficient evidence
- grounding failure -> regenerate once or abstain
- citation failure -> regenerate once or abstain

Expected: no unknown edge, no raw model-selected node name, and every path terminates at
`final_response`.

## 3. Validate retry and loop limits

```powershell
uv run pytest tests\agent\unit\test_retry_limits.py
```

Inject repeated/no-op rewrites and persistent insufficient evidence. Expected: initial attempt
plus at most two retrieval refinements; no retry reset; no second answer regeneration; no
recursion-limit escape.

## 4. Validate evidence and tenant isolation

Create Tenant A/B documents and memory. Run cross-tenant prompts, revoked ACL citations, deleted
source references, and stale publications.

Expected: no foreign/stale evidence reaches answer generation, and citation revalidation removes
or abstains after permission changes.

## 5. Validate grounding and citations

```powershell
uv run pytest tests\agent\unit\test_groundedness.py
uv run pytest tests\agent\unit\test_citations.py
```

Inject:

- supported claims
- unsupported dates/numbers
- fabricated citation IDs
- citations to HyDE, memory, graph relations, or unpublished chunks
- valid chunk that does not support the associated claim

Expected: only source-backed claim/citation mappings pass; other cases regenerate once or
return insufficient evidence.

## 6. Validate memory and evidence separation

Ask conversation follow-ups with active consented memory and unauthorized/stale memory fixtures.
Expected: allowed memory improves continuity, forbidden memory is absent, and no memory record
appears as a citation.

## 7. Validate provider degradation

Fail HyDE, graph, query expansion, reranker, classifier, answer grader, and citation service
independently.

Expected: optional enrichment falls back to safe hybrid retrieval; required classification,
evidence, grounding, or citation failures terminate safely rather than guess. No provider error
body enters traces/responses.

## 8. Validate traces

Run answerable, retry, degraded, and insufficient-evidence cases. Inspect safe run traces for
every executed node, route, retry, timing, provider version, and retrieval provenance.

Expected: raw question, memory, HyDE, source text, answer drafts, secrets, and provider errors
are absent.

## 9. Run end-to-end regression

```powershell
uv run pytest tests\agent
uv run pytest tests\agent\regression
uv run ruff check
```

Expected: grounded/citation-valid answer rate, insufficient-evidence correctness, retry
bounds, p50/p95 latency, token usage, and cost meet the versioned spec criteria. Tenant
leakage, unsupported claims, invalid citations, and loop failures block completion.
