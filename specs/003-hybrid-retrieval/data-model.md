# Data Model: Advanced Hybrid Retrieval

## Retrieval Configuration

| Field | Type | Rules |
|---|---|---|
| id, version | UUID/string | Immutable versioned profile |
| dense_candidates | int | 1-100, default 30 |
| sparse_candidates | int | 1-100, default 30 |
| hyde_candidates | int | 0-60, default 20 |
| max_query_variants | int | 0-5, default 3 |
| variants_candidates | int | 1-60, default 20 |
| rrf_k | int/float | Positive, default 60 |
| rerank_pool | int | 1-150, default 80 |
| final_min/final_max | int | Default 8/12; min <= max |
| max_per_document | int | Positive, default 4 |
| parent_context_limit | int | Positive bounded units |
| hyde_mode | enum | `off`, `auto`, `force` |
| expansion_mode | enum | `off`, `auto`, `force` |
| reranker_provider | string | Registered provider identifier |
| diversity profile | object | Validated caps and tie-breaking |
| created_at | timestamp | UTC |

Profiles cannot represent disabling mandatory tenant, ACL, publication, or active-state
filters.

## Retrieval Request

Fields: query, tenant/user/role context loaded from trusted session, optional allow-listed
metadata filters, configuration profile/version, response limits within configured bounds,
diagnostic mode, and trace correlation. Browser requests cannot override ACL or tenant scope.

## Query Plan

Fields: plan ID, configuration fingerprint, original-query signal ID, ordered/parallel signal
specifications, `hyde_decision` with safe reason, `expansion_decision`, total timeout/budget,
mandatory permission-filter fingerprint, and expected final limits.

Reserved future signal kind `graph` is accepted by the type system but no Feature 003 plan may
materialize it.

## Query Signal

| Field | Type | Rules |
|---|---|---|
| id | UUID | Ephemeral |
| kind | enum | `original_dense`, `original_sparse`, `hyde`, `expanded_dense`, `expanded_sparse`, reserved `graph` |
| query_ref | opaque string | No raw generated/user text in persisted traces |
| candidate_limit | int | Bounded by configuration |
| enabled | bool | Planner output |
| hyde_used | bool | True only for hypothetical signal |
| generated | bool | True for HyDE or expansion |

The in-memory service holds generated text only for the stage lifetime. It is not a candidate,
chunk, citation, or durable retrieval trace.

## Candidate

Fields: stable chunk ID, document/source/publication/parent IDs, source reference, rank, score,
signal kind, text, bounded parent context ref, location, tenant/ACL metadata, content hash,
pipeline/embedding fingerprint, and retrieval trace stage IDs.

Validation requires tenant, active publication, permission key/version, source reference,
stable chunk ID, and parent/document consistency. Invalid candidates fail closed.

## Fused Candidate

Fields: stable identity, summed RRF score, contributing ranks/signals, deduplication decision,
content hash, candidate payload, authorized parent state, and deterministic tie-break key.

## Reranked Candidate

Fields: fused candidate reference, reranker provider/model, score, batch, elapsed time, and
status. Reranker score cannot create evidence or bypass prior validation.

## Evidence Passage

Fields: stable chunk ID, parent ID, document/source/publication IDs, evidence text, bounded
parent context, locations, permission scope, fusion contribution summary, reranker score when
available, and citation key.

No raw user query, hypothetical passage, expanded query, or model prompt is part of this model.

## Retrieval Diagnostic

Fields: retrieval/config IDs, stage durations, counts at search/fusion/dedup/rerank/final,
HyDE/expansion state, applied filter categories, provider/model identities, retry counts, safe
degraded reason, token/usage estimates, and trace ID. Sensitive values and source content are
excluded.

## Evaluation Record

Fields: dataset/config versions, labeled query identity, expected evidence IDs and permission
scope, profile, actual evidence IDs/ranks, recall/nDCG/top-relevance, security outcome, p50/p95
latency, token/provider usage, cost estimate, and run timestamp.

## Qdrant point contract

Each searched point must carry indexed dense and sparse named vectors plus payload fields
`tenant_id`, `publication_id`, `active_publication`, `document_id`, `chunk_id`, `parent_id`,
`source_id`, `source_ref`, `permission_key`, `acl_version`, `lifecycle`, `source_type`,
`content_type`, and `location`.

Payload indexes are required for mandatory filter predicates and common metadata filters.
