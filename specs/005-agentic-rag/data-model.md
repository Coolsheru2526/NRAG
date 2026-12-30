# Data Model: Self-Corrective Agentic RAG

## Agent State

### Immutable identity fields

| Field | Type | Rules |
|---|---|---|
| run_id | UUID | Created before graph execution |
| user_id | UUID | Trusted authenticated identity; node-immutable |
| tenant_id | UUID | Trusted active tenant; node-immutable |
| conversation_id | UUID | Trusted authorized conversation; node-immutable |
| original_question | string | Non-empty, bounded; node-immutable |
| idempotency_key | string | Unique per tenant operation |
| workflow_version | string | Required |

### Mutable typed fields

| Field | Type | Rules |
|---|---|---|
| query_type | enum | `direct_lookup`, `exploratory`, `multi_hop`, `ambiguous`, `no_retrieval` |
| active_query | string | Bounded; starts as original question |
| rewritten_queries | list[string] | Append-only; max 2 refinements |
| retrieval_plan | RetrievalPlan | Required after planner |
| memory_context | MemoryContext | Authorized conversation/personal references |
| retrieved_documents | list[Candidate] | Permission-filtered search candidates |
| graph_context | GraphCandidateContext | Empty unless graph selected |
| hyde_text | ephemeral string | Never evidence/checkpoint/citation |
| fused_documents | list[Candidate] | Deduplicated candidates |
| reranked_documents | list[Candidate] | Bounded candidates |
| selected_context | list[EvidenceChunk] | Citation-eligible source chunks only |
| document_grade | RelevanceGrade | Required before answer |
| generated_answer | AnswerCandidate or null | Ephemeral structured claims/citations |
| citation_references | list[CitationReference] | Must resolve into selected context |
| groundedness_score | float/grade | 0-1 plus label |
| retry_count | int | 0-2; monotonic |
| answer_retry_count | int | 0-1; monotonic |
| final_status | enum | pending/answered/insufficient_evidence/cancelled/failed_safe |
| safe_error | string | Nullable safe error code |
| trace | NodeTrace list | Append-only safe records |

State validators reject writes to immutable fields, `retry_count > 2`, `answer_retry_count > 1`,
unknown enums, oversized lists, and citations not built from stable source IDs.

## Retrieval Plan

Fields: query fingerprint, use memory, use rewrite, use HyDE, use graph, candidate and context
limits, RRF/profile version, reranker, retry threshold, and safe reason codes. Mandatory tenant,
document, publication, and permission policies are not toggleable.

## Memory Context

Fields: short-term references, eligible long-term references, scope, consent/retention version,
and relevance. Raw bodies are available to the answer node in bounded ephemeral form but not
serialized to traces or citation models.

## Evidence Chunk

Fields: stable chunk/document/source/publication IDs, parent ID, text, bounded parent context,
source location/reference, relevance score, rerank score, permission scope, and retrieval
provenance signals. This is the only state type accepted as citable evidence.

## Answer Candidate

Fields: structured claims, each with claim ID, text, support evidence IDs, and proposed
citation IDs; opening/uncertainty text; provider/model version; generation attempt; and usage.
The candidate is not final until grounding and citation validation pass.

## Citation Reference

Fields: citation ID, claim ID, chunk ID, source ID, source reference, support span/hash, active
publication/version, and validation state. References to HyDE, rewrite, memory, graph paths, or
answer-only text are invalid by type.

## Relevance and Groundedness Grades

`RelevanceGrade`: sufficient/insufficient, per-document relevance, missing-support reason,
confidence, grader version.

`GroundednessGrade`: grounded/unsupported/partially_supported, claim-level supported IDs,
unsupported claim IDs, score, grader version.

## Node Trace

Fields: node name, transition decision, start/end/duration, attempt, provider/model, token/usage
counts, retry count, input/output fingerprints, retrieval trace IDs, safe status/error, and
version. No source/question/memory/generated passages are stored.

## Terminal Status

- `answered`: grounded candidate and all citations valid; permissions revalidated.
- `insufficient_evidence`: relevance exhausted or evidence/grounding/citation cannot be
  validated.
- `cancelled`: trusted cancellation or timeout boundary.
- `failed_safe`: unexpected provider/system failure mapped to non-disclosing terminal behavior.
