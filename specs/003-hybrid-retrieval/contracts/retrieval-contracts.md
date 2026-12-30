# Internal Retrieval Contracts

## Retrieval service

```text
retrieve(request: RetrievalRequest, principal: TrustedPrincipal) -> RetrievalResult
```

The route supplies no trusted tenant or permission values from browser payload. The service
loads the active trusted context, builds the plan, executes providers, and returns evidence
only.

## Search provider

```text
search_dense(query_embedding, filter, limit) -> RankedSignal[]
search_sparse(sparse_query, filter, limit) -> RankedSignal[]
```

Every provider call requires an immutable `CanonicalPermissionFilter`. Provider adapters must
not relax or merge filters in ways that remove mandatory predicates.

## Qdrant filter

`CanonicalPermissionFilter` fields are derived from trusted context:

```text
tenant_id = active_tenant
active_publication = true
lifecycle = active
permission = trusted document/user ACL predicate
acl_version = current allowed version
metadata = allow-listed user filters
```

Adapters translate this once into Qdrant payload conditions for both dense and sparse APIs.
Filter equality/fingerprint is asserted before every optional signal.

## Query planner

Input: original query, configuration, trusted context, dependency health/budgets.

Output: deterministic `QueryPlan` with original dense and sparse signals plus optional HyDE and
expanded-query signals. Auto HyDE and expansion decisions record a safe reason code. The planner
never has access to provider text output and never returns generated text.

## HyDE provider

```text
generate_hypothesis(query, limits) -> Hypothesis
```

Hypothesis is ephemeral with text, provider/model, usage, and expiry. The text can only be
embedded and searched; no evidence serializer accepts the hypothesis type.

## Query expansion provider

```text
expand(query, max_variants, limits) -> QueryVariant[]
```

Variants are bounded, deduplicated, and ephemeral. They cannot replace the original-query
signals and are recorded only as variant count/fingerprint metadata.

## Rank fusion

```text
rrf(signals, stable_id, k, weights) -> FusedCandidate[]
```

Ranks are one-based. A missing stable ID fails candidate validation. Result order is
deterministic; ties use stable-ID sorting. RRF consumes ranks and never raw provider scores as
the primary fusion metric.

## Deduplication

Exact stable-ID duplicates combine contributions. Near-duplicates use normalized content hash
and configured token overlap. The selected representation must retain the strongest permitted
source identity and all contributing ranks in diagnostics.

## Parent expander

```text
expand(candidates, tenant_context, publication_context, limits) -> ExpandedCandidate[]
```

It resolves only a parent with matching tenant, document, publication, and active state.
Expansion is bounded and returns child text plus parent context; a missing/stale parent either
keeps child-only evidence or removes the candidate under strict configuration.

## Reranker provider

```text
rerank(query, candidates, limit, timeout) -> RerankedCandidate[]
```

Provider validation requires one bounded score per submitted candidate, stable candidate
identity, model/version metadata, and batch completion. Initial adapter: BGE Reranker v2 M3.
Alternative providers implement the same method and are evaluated without changing
orchestration.

## Diversity selector

```text
select(candidates, count_range, per_document_limit, context_limit) -> EvidencePassage[]
```

Selection is deterministic and source-aware. It cannot choose from invalid, unauthorized,
unpublished, generated, or degraded-failure evidence.

## Trace recorder

Records stage name, duration, counts, provider identity/version, retry, fallback, configuration
fingerprint, and safe reason codes. It rejects fields containing raw query text, hypothetical
or expanded text, source text, vector data, secrets, or exception bodies.

## Future graph provider

```text
search_graph(query/context, permission_filter, limit) -> RankedSignal[]
```

Reserved for Feature 004. It is not registered or executed by Feature 003.
