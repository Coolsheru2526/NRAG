# Memory and Frontend Contracts

## Memory scope and layers

Trusted scope is owner + workspace + optional authorized conversation. Short-term checkpoint
state is bounded by owner/conversation and TTL. PostgreSQL is authoritative for consent,
policy, summaries, structured memories, source provenance, versions, and deletion. A dedicated
Qdrant collection contains semantic memory points only.

## Promotion

Only allow-listed stable preferences or project context can be promoted. Policy, consent,
stability, sensitivity, confidence, and source category are checked before PostgreSQL/Qdrant
writes. Ordinary messages, secrets, sensitive categories, transient details, and document
facts are rejected or remain conversation-only.

## Retrieval

`retrieve_for_run(scope, query, limits) -> MemoryContext(non_evidence=true)`

Qdrant mandatory filters cover owner/workspace/active/consent/policy/expiry. Results are
revalidated against PostgreSQL and remain separate from Feature 003-style evidence/RRF.

## Review, retention, deletion

Users list, correct, revoke, and delete their own memory. Memory correction creates a new
version and invalidates the old semantic point. Expiration/deletion disables visibility first,
then tracks Qdrant, PostgreSQL, summary/checkpoint, cache, and outbox layers.

## Frontend contract

Protected App Router layout loads session before tenant/owner data. The typed client uses
credentialed requests and CSRF, handles 401/403/404/409/422/429/503 safely, and never stores
session tokens or password material.

Required states:

- Upload accepted/processing/ready/failed/retry/delete
- Citation drawer with page/slide/sheet/bbox/timestamp
- Chat answered/streaming/degraded/insufficient-evidence
- Retrieval trace: dense/sparse/HyDE/graph/rerank/fusion counts
- Agent trace: node route/retry/grounding/citation status
- Memory review/correct/revoke/delete
- Safe permission-denied and provider-unavailable states

The UI uses no private data until server session validation succeeds.
