# Phase 0 Research: User and Conversation Memory

## Short-term checkpointing

- **Decision**: Use LangGraph checkpointing for resumable short-term state, keyed by trusted
  tenant/user/conversation namespace and bounded by inactivity/terminal TTL.
- **Rationale**: It integrates with agent execution and avoids inventing a second workflow
  resume model.
- **Alternatives considered**: PostgreSQL-only conversation state can persist too much workflow
  detail. In-memory state is not resumable across workers.

## LangGraph Store

- **Decision**: Use installed-version LangGraph Store interfaces behind a local adapter where
  they provide namespace-safe get/put/search/delete. Fall back to PostgreSQL-backed structured
  operations through the same port if capabilities differ.
- **Rationale**: The memory service should not depend on assumed version features or let a
  Store API become the policy authority.
- **Alternatives considered**: Direct version-specific Store calls create brittle coupling.

## Authoritative store

- **Decision**: PostgreSQL is authoritative for structured memories, consent, tenant policy,
  summaries, versions, expiration, and deletion state. Qdrant is an index that can be rebuilt.
- **Rationale**: Transactional lifecycle, review, and audit controls are stronger in the
  durable relational store.
- **Alternatives considered**: Qdrant-only memory loses transactional consent/version review.

## Semantic memory

- **Decision**: Use a dedicated Qdrant collection and deterministic memory/version point IDs.
  Mandatory payload filters scope tenant/user/status/consent/policy/expiry.
- **Rationale**: Separation prevents accidental mixing with enterprise document chunks and
  allows strict revalidation.
- **Alternatives considered**: A shared Qdrant collection risks filter drift and accidental
  citation of memory.

## Memory extraction

- **Decision**: Promote only allow-listed stable preferences/project context after consent,
  tenant policy, category, sensitivity, and confidence checks. Every candidate records an
  allow/reject reason.
- **Rationale**: Durable memory is selective rather than an automatic transcript sink.
- **Alternatives considered**: Store every message is prohibited by constitution. Always ask
  for confirmation is safer but too disruptive for established opt-in consent.

## Summarization

- **Decision**: Generate bounded versioned conversation summaries over explicit message ranges.
  Summaries refresh and record source hashes; they are short-term unless separately eligible.
- **Rationale**: Context can remain bounded without losing references.
- **Alternatives considered**: Unbounded rolling summaries can accumulate stale/sensitive
  detail. Raw message-only prompts exceed context limits.

## Namespace strategy

- **Decision**: Use trusted composite tenant/user/conversation for checkpoints and tenant/user
  plus memory ID/version for durable/semantic records.
- **Rationale**: It is simple to enforce at repository and vector-filter boundaries.
- **Alternatives considered**: User-only namespace risks same-user cross-tenant memory leakage.
  Conversation-only scope loses user-level preferences.

## Retention and deletion

- **Decision**: Store expiration on every memory, process invisibility before deletion, and
  track each physical/logical layer in an idempotent workflow.
- **Rationale**: Consent revocation and deletion must stop use immediately while still recovering
  from partial failure.
- **Alternatives considered**: Best-effort deletion cannot prove completion. Hard delete first
  loses retry and audit state.

## RAG separation

- **Decision**: Provide `MemoryContext` with `non_evidence` classification. It never enters
  document RRF, selected source chunks, or citation IDs.
- **Rationale**: Personal context can help continuity without becoming false enterprise
  evidence.
- **Alternatives considered**: Combining memory and documents in one retrieval would blur
  provenance and authorization semantics.
