# Data Model: NRAG1 POC

## Shared identity

All durable IDs are UUIDs or deterministic stable string IDs. Every owner-scoped row includes
`owner_id` and, where applicable, `workspace_id`. Timestamps are UTC. Mutable records use
optimistic `version`.

## User and session

**User**: id, email normalized unique, Argon2 password hash, display name, status, timestamps.
**Session**: hashed opaque token in Redis, user/workspace IDs, expiry, security version; raw
token is never persisted.

## Source, run, and publication

**SourceObject**: id, owner/workspace, document ID, original filename, object key, digest,
declared/detected MIME, size, status, deletion state, timestamps.

**IngestionRun**: id, source/document IDs, pipeline fingerprint, idempotency key, state,
current stage, attempt, expected/completed items, safe error, start/finish, timestamps.
States:

```text
queued -> validating -> storing -> parsing -> enriching -> normalizing
       -> chunking -> embedding -> indexing -> publishing -> completed
any active -> failed | cancelled | deleting
failed -> queued
completed -> deleting -> deleted
```

**PipelineVersion**: immutable parser/OCR/VLM/ASR/embedding/chunking/schema/model fingerprints.
No secret values are included.

**Publication**: id, source/document/run/pipeline IDs, state
`staging|published|superseded|rollback|deleted`, expected/actual point count, manifest digest,
timestamps. `Document.active_publication_id` is the visibility boundary.

## Canonical document and chunks

**CanonicalBlock**: stable block ID, kind (`heading`, `paragraph`, `list`, `table`, `code_like`,
`image`, `visual_description`, `transcript`, `caption`, `footnote`), text, reading order,
structure path, parent block, and optional page/slide/sheet/cell range/bbox/image region/track/
start/end timestamp. It includes parser/provider identity and confidence.

**ParentChunk**: stable ID, owner/document/run IDs, structure path, bounded context, ordered
block IDs, location range, pipeline/chunking version, created time.

**ChildChunk**: stable ID, owner/document/run/publication/parent IDs, text, bounded parent
context, content hash, source block IDs, location, owner permission scope, embedding provider
fingerprint, and created time.

Stable IDs derive from owner, source digest, normalized source location, block/structure
identity, pipeline chunking fingerprint, and content hash.

## Qdrant document payload

Named dense and sparse vectors. Required payload:

```text
owner_id, workspace_id, document_id, publication_id, active_publication,
chunk_id, parent_id, source_id, source_ref, permission_key, acl_version,
source_type, content_type, location, pipeline_fingerprint, embedding_fingerprint
```

Indexes cover owner, publication, document, permission, and source metadata. Memory uses a
separate collection and payload schema.

## Graph

**EntityMention**: tenant/owner, type, alias/surface form, normalized form, attributes,
confidence, chunk/publication/contribution references.

**CanonicalEntity**: stable owner-scoped ID, type, canonical name, aliases, resolution version,
active support state.

**RelationshipAssertion**: stable ID, typed subject/relation/object, confidence/review status,
and assertion evidence—not unconditional truth.

**GraphContribution**: owner/document/publication IDs, graph extractor/resolver/schema versions,
state, completeness manifest.

**SupportEdge**: relation/entity to active chunk/document/publication/contribution. A fact has no
retrieval visibility without support.

## Retrieval models

**RetrievalPlan**: configuration version, dense/sparse/HyDE/expansion/graph decisions, limits,
owner filter fingerprint, diversity/rerank profile.

**Candidate**: signal, rank, score, stable chunk/document/source/publication IDs, parent,
location, owner scope, content hash, RRF contributions.

**EvidenceChunk**: final source-backed text/context, source and location references, provenance
signals, fused/reranked scores, citation key. Only this type is citable.

## Agent state

Required fields:

```text
run_id, user_id, workspace_id, conversation_id, original_question,
active_query, rewritten_queries, query_type, retrieval_plan, memory_context,
retrieved_documents, graph_context, fused_documents, reranked_documents,
selected_context, generated_answer, citation_references, retry_count,
answer_retry_count, groundedness_score, final_status, trace
```

Identity and original question are immutable. `retry_count` is 0-2 and
`answer_retry_count` is 0-1. `final_status` is
`running|answered|insufficient_evidence|cancelled|failed_safe`.

## Memory

**MemoryPolicy/Consent**: owner/workspace, allowed categories, opt-in state/version, retention,
expiry/completion policy.

**StructuredMemory**: stable ID, owner, category, text, source type/reference/range, source and
policy/consent versions, status, version, created/updated/expires times.

**SemanticMemory**: deterministic point ID for memory/version; dedicated Qdrant payload with
owner, active, consent/policy, expiry, category, and authoritative memory ID.

**ConversationSummary/Checkpoint**: bounded owner/conversation state, source range/hash,
summary/checkpoint version, creation/expiry.

## Audit and evaluation

**AuditEvent**: actor, owner/workspace, action, target, outcome, safe reason/context, trace ID,
time. Source/message/memory bodies are excluded.

**EvaluationRun**: dataset/config/version, modality/query cases, quality/security/retry/latency/
token/cost metrics, and comparison baseline.

## Deletion workflow

Deletion layers are tracked independently: publication visibility, Qdrant document/memory
points, Neo4j contribution/support, PostgreSQL chunks/conversation/memory metadata, MinIO
objects/artifacts, checkpoints/cache, and audit completion. A workflow is complete only when
all required layers succeed.
