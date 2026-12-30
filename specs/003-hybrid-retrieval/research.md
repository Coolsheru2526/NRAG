# Phase 0 Research: Advanced Hybrid Retrieval

## Qdrant dense and sparse retrieval

- **Decision**: Store named dense and sparse vectors on each published chunk point. Execute
  dense and sparse searches against the same collection snapshot and identical payload filter.
- **Rationale**: Qdrant can preserve source payloads and apply tenant/ACL/publication filters
  before returning candidates, while named vectors keep modalities explicit.
- **Alternatives considered**: A separate sparse index introduces consistency and permission
  drift. Application-side filtering is unsafe and inefficient.

## BM25-compatible sparse search

- **Decision**: Produce sparse term weights with a configurable sparse encoder compatible with
  BM25-style relevance and query-time term scoring.
- **Rationale**: The retrieval interface can treat sparse ranking as a typed signal without
  coupling to a particular tokenizer.
- **Alternatives considered**: Exact token intersection has weak ranking. SQL full-text search
  would require a second permission-filter implementation.

## Permission filter construction

- **Decision**: A single `PermissionFilterBuilder` creates mandatory tenant, active
  publication, lifecycle, and ACL predicates from trusted context. Every signal accepts the
  same immutable filter.
- **Rationale**: Search configuration cannot accidentally weaken security, and unit tests can
  verify filter equivalence across strategies.
- **Alternatives considered**: Adapter-local filters duplicate security logic. Client filters
  are untrusted and cannot represent authoritative membership.

## Hybrid fusion

- **Decision**: Use weighted-capable RRF with one-based ranks, deterministic stable-ID
  aggregation, and configurable RRF constant, initially 60.
- **Rationale**: RRF does not require score calibration between dense and sparse systems and
  extends naturally to HyDE, expanded-query, and future graph rankings.
- **Alternatives considered**: Normalized score interpolation is provider-dependent.
  Interleaving cannot aggregate repeated evidence across many signals cleanly.

## HyDE planning

- **Decision**: Support `off`, `auto`, and `force`. Auto bypasses very short/simple direct
  lookups and exact identifiers, while complex paraphrase/terminology-mismatch queries may use
  it within token and timeout budgets.
- **Rationale**: HyDE improves recall selectively but imposes cost and introduces a generated
  signal that must be isolated.
- **Alternatives considered**: Always-on HyDE increases latency and can amplify drift. Manual
  only prevents safe automatic behavior experiments.

## Multi-query expansion

- **Decision**: Generate at most three variants with bounded length, deduplicate variants, and
  preserve the original query as an independent signal.
- **Rationale**: A small cap limits cost and candidate explosion while enabling terminology and
  perspective variation.
- **Alternatives considered**: Unlimited expansion produces unstable latency. No expansion
  misses useful recall gains on complex questions.

## Parent expansion

- **Decision**: Resolve parent context only for the current document/publication and authorized
  tenant. Return child text plus bounded parent context, not a full document.
- **Rationale**: Parent context improves grounding without undermining precise child citations.
- **Alternatives considered**: Replacing child text with parent-only content loses relevance.
  Unlimited expansion can exceed context limits and expose unrelated sections.

## Deduplication and diversity

- **Decision**: Deduplicate by stable chunk ID first, then by normalized content hash and token
  overlap. Apply configurable per-document, parent, and source-type caps after reranking.
- **Rationale**: Exact and repeated content should not consume the compact evidence budget, and
  source variety improves coverage.
- **Alternatives considered**: Reranking alone does not prevent repeated evidence. Aggressive
  random diversity harms deterministic evaluation.

## Reranking

- **Decision**: BGE Reranker v2 M3 is the first implementation behind `RerankerProvider`.
  Bound its candidate pool, batch input, and timeout; fall back to RRF ranking on failure.
- **Rationale**: It is a strong initial multilingual cross-encoder candidate and can be replaced
  or benchmarked through a provider protocol.
- **Alternatives considered**: Hardwiring one reranker prevents evaluation. Reranking every
  search result is unbounded and unnecessary.

## Diagnostics

- **Decision**: Store structured stage timing/count/provider decisions and safe fallback codes.
  Exclude raw user query, generated passages, evidence text, and provider exception bodies.
- **Rationale**: Quality and cost can be analyzed without creating a sensitive log store.
- **Alternatives considered**: Full-payload traces ease debugging but violate privacy and may
  leak enterprise content.

## Evaluation

- **Decision**: Maintain a versioned labeled dataset and compare dense, sparse, hybrid, HyDE,
  expansion, and reranker profiles on recall, top-result relevance, permission correctness,
  diversity, latency, tokens, and estimated cost.
- **Rationale**: Starting candidate counts are hypotheses, not universal constants.
- **Alternatives considered**: Ad hoc tests cannot justify configuration changes or detect
  regressions.

## Future graph signal

- **Decision**: Reserve a graph `SignalKind` and ranked-result contract but register no graph
  provider in Feature 003.
- **Rationale**: Feature 004 can enter the existing RRF pipeline with the same permission and
  provenance invariants.
- **Alternatives considered**: Coupling graph traversal now adds out-of-scope dependencies and
  obscures retrieval quality baselines.
