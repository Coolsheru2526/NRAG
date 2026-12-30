# Implementation Plan: Advanced Hybrid Retrieval

**Branch**: `003-hybrid-retrieval` | **Date**: 2026-12-28 | **Spec**: [spec.md](./spec.md)

## Summary

Implement a modular, permission-safe retrieval pipeline over published child chunks in Qdrant.
The orchestrator creates a query plan, runs configurable dense and sparse searches with the
same payload filters, optionally adds HyDE and bounded multi-query signals, fuses rankings with
Reciprocal Rank Fusion, deduplicates stable identities, expands authorized parents, reranks a
bounded candidate pool, applies source diversity, and returns 8-12 grounded passages with full
provenance and safe diagnostics.

BGE Reranker v2 M3 is the initial cross-encoder implementation behind a `RerankerProvider`
protocol so alternatives can be benchmarked. Graph candidates are intentionally not queried;
the query-plan model reserves a future graph signal port for Feature 004.

## Technical Context

**Language/Version**: Python 3.12+

**Primary Dependencies**: FastAPI, Pydantic 2.x, Qdrant client and collection/query APIs,
Feature 002 embedding provider interface, PostgreSQL/SQLAlchemy for parent/publication
authorization lookups, configurable generation provider for HyDE and query expansion,
BGE Reranker v2 M3 adapter, pytest and evaluation tooling

**Storage**: Qdrant for dense and sparse vectors plus indexed retrieval payloads; PostgreSQL
for publication state, parent context, permission revalidation, configuration versions, and
retrieval/evaluation metadata

**Testing**: pytest unit tests for planner, RRF, filtering, deduplication, diversity, and
selection; Qdrant integration containers; contract tests; versioned quality regression suite;
load and latency checks

**Target Platform**: Container-friendly Linux API and model/reranker runtime; browser consumers
use typed versioned contracts

**Project Type**: Modular backend retrieval service with provider adapters and optional
diagnostic/evaluation endpoints

**Performance Goals**: 95% of interactive retrievals complete within 3 seconds under the
documented standard workload; 8-12 final passages; bounded candidate and reranker pools

**Constraints**: Tenant and document permissions are identical for every signal and fail
closed; no generated text is evidence; published active chunks only; provider, candidate,
reranker, HyDE, expansion, context, and result limits are configurable; no graph or answer
generation in Feature 003

**Scale/Scope**: Dense/sparse/hybrid retrieval, optional query enrichment, parent expansion,
deduplication, diversity, cross-encoder reranking, diagnostics, and evaluation

## Technical Defaults

All values are starting experimental defaults in a versioned configuration:

| Setting | Default |
|---|---:|
| Dense candidates | 30 |
| Sparse candidates | 30 |
| HyDE candidates | 20 maximum |
| Expanded query candidates per variant | 20 maximum |
| Query variants | 3 maximum |
| RRF constant | 60 |
| Reranker candidate pool | 80 maximum |
| Final passages | 10, range 8-12 |
| Maximum passages per document | 4 unless diversity profile changes |

Configuration validation prevents negative or unbounded values. No profile may disable
tenant, document, publication, or stale-permission filtering.

## Constitution Check

*GATE: Passed before Phase 0; re-evaluated after Phase 1.*

| Constitution requirement | Compliance |
|---|---|
| Modular architecture | Query planning, signal execution, permission filters, fusion, deduplication, parent expansion, reranking, selection, traces, and evaluation are separate modules behind typed interfaces. |
| Explicit interfaces | Retrieval providers and reranker providers use protocols; graph execution is represented only as a reserved future signal extension. |
| Enterprise security | A single trusted `PermissionFilter` builder produces mandatory Qdrant filters for every dense, sparse, HyDE, and expanded-query search. Candidates fail closed on missing ACL/publication metadata. |
| Retrieval quality | Dense, sparse, RRF, HyDE, expansion, parent-child context, deduplication, diversity, and reranking are independently configurable and measurable. |
| HyDE evidence boundary | Hypothetical passages and expanded queries are signal inputs only and cannot enter candidate payloads, citations, or returned evidence. |
| Provenance | Stable chunk/document/source/parent/publication/location/permission references survive every stage. |
| Observability | Stage plans, candidate counts, filters, provider versions, timing, retries, and degraded fallback are traced without source/query/generated content. |
| Testing | Unit, Qdrant integration, permission, failure, quality regression, latency, token, and cost checks are planned. Tenant isolation and generated-evidence failures block release. |
| Maintainability | Pydantic schemas, protocols, focused modules, configuration versions, and evaluation datasets are required. |
| Delivery discipline | Graph retrieval and answer generation are excluded while extension points remain explicit. |

No justified violations are required.

## Project Structure

### Documentation (this feature)

```text
specs/003-hybrid-retrieval/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── contracts/
    ├── api-contract.md
    └── retrieval-contracts.md
```

### Source Code (repository root)

```text
apps/backend/src/nexus/retrieval/
├── api/
├── config.py
├── schemas/
│   ├── request.py
│   ├── candidate.py
│   ├── evidence.py
│   └── diagnostics.py
├── domain/
│   ├── planner.py
│   ├── rrf.py
│   ├── deduplication.py
│   ├── parent_expansion.py
│   ├── diversity.py
│   ├── selection.py
│   └── evidence.py
├── permissions/
│   ├── context.py
│   └── qdrant_filters.py
├── providers/
│   ├── protocols.py
│   ├── hyde.py
│   ├── query_expansion.py
│   └── rerankers/
│       ├── base.py
│       └── bge_m3_v2.py
├── search/
│   ├── dense.py
│   ├── sparse.py
│   ├── hyde.py
│   ├── multi_query.py
│   └── qdrant.py
├── traces/
│   ├── models.py
│   └── recorder.py
├── evaluation/
│   ├── runner.py
│   ├── metrics.py
│   └── regression.py
└── services/
    └── retrieval.py

apps/backend/tests/retrieval/
├── unit/
│   ├── test_planner.py
│   ├── test_rrf.py
│   ├── test_filters.py
│   ├── test_deduplication.py
│   └── test_reranking.py
├── integration/
│   └── test_qdrant_retrieval.py
├── security/
└── regression/
```

**Structure Decision**: Retrieval owns orchestration and provider boundaries while it reuses
Feature 002 chunk/provenance contracts and Feature 001 authentication/authorization. Qdrant
adapters are isolated from ranking policy, and no API route implements permission or fusion
logic.

## Query Planning and Execution

1. Validate the typed request and load trusted tenant/user/permission context.
2. Resolve the active configuration version and evidence limits.
3. Build one canonical `PermissionFilter`, including tenant, active publication, document ACL,
   lifecycle, and optional allow-listed metadata filters.
4. Use the original query for dense embedding and sparse search.
5. Select HyDE using `off`, `auto`, or `force`: auto bypasses simple exact/short queries and
   activates for likely lexical-semantic mismatch when budget permits.
6. When enabled, generate bounded hypothetical passage and perform a dense-only search using
   the same canonical filter; never retain its text in evidence.
7. Generate at most three bounded query variants when configured; each variant becomes a
   separate ranked signal and uses the same filter.
8. Execute dense, sparse, HyDE, and expanded-query searches concurrently within a total
   timeout and abort optional degraded signals without aborting original-query retrieval.
9. Normalize signal results and apply an invariant permission/candidate validation check.
10. Fuse ranks with `score = Σ 1 / (rrf_k + rank)` per stable chunk identity.
11. Deduplicate identities and near-identical text, preserving the strongest source references.
12. Expand authorized parent context and discard stale/cross-publication parents.
13. Rerank a configurable bounded candidate pool, defaulting to BGE Reranker v2 M3.
14. Apply deterministic diversity and 8-12 passage final limits.
15. Revalidate publication and permission state before response.
16. Record safe diagnostics and return only evidence-bearing records.

## Qdrant Search and Permission Filters

Qdrant payloads are required to contain:

```text
tenant_id, active_publication, publication_id, document_id, chunk_id, parent_id,
source_id, source_ref, permission_key, acl_version, lifecycle, source_type,
content_type, location, model/fingerprint metadata
```

The trusted builder creates a conjunction that cannot be removed by profile overrides:

- `tenant_id == authenticated active tenant`
- `active_publication == true`
- publication/document status is active
- ACL predicate matches the user's trusted permission set/version
- requested allow-listed metadata filters

Dense search uses named dense vectors. Sparse search uses named sparse vectors; BM25-compatible
token weights are produced at indexing/query time through the sparse embedding capability.
HyDE and expansion use the same payload filter and are never used to populate Qdrant with
generated evidence.

## Fusion and Selection

RRF uses one-based ranks and a configured constant. Candidate lists are labeled by signal type
for diagnostics. After fusion, stable identities are deduplicated first; near-duplicate content
uses a deterministic content hash/token-overlap policy and retains the highest contribution
with the most complete provenance.

Parent expansion occurs before reranking so the cross-encoder can score the child plus bounded
authorized parent context. Final diversity applies deterministic constraints across document,
parent, and source type. Ties resolve by fused score, original dense/sparse rank, stable chunk
ID, then publication timestamp.

## Reranking Provider

`RerankerProvider.rerank(query, candidates, limit, timeout)` returns bounded scores and provider
metadata. `BgeRerankerM3V2` is the initial implementation, selected by configuration. The
adapter performs query-passage batching, validates one score per candidate, and supports local
or hosted runtime wiring without changing the service interface.

If reranking times out, fails, or exceeds a safe candidate pool, the service retains the fused
ranking and marks `degraded=true`. Alternate rerankers can be benchmarked through the same
evaluation harness.

## Retrieval Traces

Each retrieval records a trace with configuration fingerprint, stage timings, candidate
counts, applied filter categories (not values where sensitive), HyDE/expansion decision and
usage, provider/model IDs, retries, degraded reasons, and final counts. Raw query, generated
passage, expanded variants, source text, vector values, secrets, and Qdrant exception bodies
are excluded from routine logs.

## Future Graph Extension

The planner reserves `graph` as an optional `SignalKind`, but no graph provider or graph
candidate execution is registered in this feature. Feature 004 can contribute a ranked signal
that accepts the same trusted permission filter and stable chunk/source contract, after which
RRF can fuse it without changing existing dense/sparse orchestration.

## Phase 0 Research

See [research.md](./research.md) for decisions on Qdrant named vectors, BM25-compatible sparse
signals, RRF, HyDE gating, candidate limits, parent expansion, reranking, diagnostics, and graph
extension. All planning decisions are resolved.

## Phase 1 Design

- Typed domain and trace data: [data-model.md](./data-model.md)
- Retrieval HTTP contract: [contracts/api-contract.md](./contracts/api-contract.md)
- Internal provider, planner, Qdrant, and ranking contracts:
  [contracts/retrieval-contracts.md](./contracts/retrieval-contracts.md)
- Validation procedure: [quickstart.md](./quickstart.md)

### Post-design Constitution Check

The design passes all gates. One invariant filter builder is used for every Qdrant signal,
authorization is revalidated before evidence delivery, generated query signals cannot enter
the evidence model, provenance survives fusion and reranking, and diagnostics exclude sensitive
content. BGE reranking remains replaceable, graph retrieval is only an extension port, and all
starting limits are versioned and evaluable.

## Complexity Tracking

No constitution violations or exception justifications are required.
