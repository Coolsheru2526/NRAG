# Implementation Plan: User and Conversation Memory

**Branch**: `006-user-memory` | **Date**: 2026-12-28 | **Spec**: [spec.md](./spec.md)

## Summary

Implement three governed memory layers. LangGraph checkpointing stores short-term resumable
conversation state in a tenant/user/conversation namespace with bounded retention. PostgreSQL is
the authoritative store for consent, policy, structured long-term memories, summaries, source
provenance, and deletion workflows. Qdrant stores embeddings for eligible structured memories
in a dedicated memory collection with mandatory tenant/user/user-consent payload filters.

An extraction policy promotes only stable, allowed, consented preferences or project context;
ordinary messages remain short-term by default. Feature 005 receives a separate typed
`MemoryContext`, never enterprise evidence or citations. User review, correction, revocation,
expiration, and deletion synchronize authoritative PostgreSQL records with Qdrant, checkpoints,
summaries, and caches.

## Technical Context

**Language/Version**: Python 3.12+

**Primary Dependencies**: LangGraph checkpointing and Store abstractions supported by the
installed version, FastAPI, Pydantic 2.x, SQLAlchemy 2.x, Alembic, PostgreSQL, Qdrant, configured
embedding provider from Feature 002/003 boundaries, Feature 001 authorization/audit, pytest

**Storage**: LangGraph checkpoint store for short-term state; PostgreSQL for policies, consent,
authoritative memories, summaries, provenance, expiration, and deletion; Qdrant dedicated memory
collection for semantic vectors and payloads

**Testing**: pytest; checkpoint-store contract tests; PostgreSQL repository/integration tests;
Qdrant integration tests; user/tenant isolation security suite; retention/deletion failure
injection; retrieval relevance regression tests

**Target Platform**: Container-friendly Linux backend and workers with reproducible local
PostgreSQL, Qdrant, and checkpoint-store dependencies

**Project Type**: Modular backend memory service integrated through a typed interface with
LangGraph agent orchestration

**Performance Goals**: 95% of conversation resumptions restore bounded state within 2 seconds;
bounded memory retrieval per query; immediate retrieval invisibility on deletion/revocation

**Constraints**: Trusted tenant/user/conversation scope; no default long-term persistence of
ordinary messages; consent and tenant policy required; PostgreSQL authority; Qdrant is a
rebuildable index; no memory-document collection mixing; memory cannot become document
citations; complete idempotent deletion across representations

**Scale/Scope**: Short-term checkpoint/summaries, selective long-term structured and semantic
memory, policy/consent, review/correction, expiration, deletion, and RAG agent integration

## Constitution Check

*GATE: Passed before Phase 0; re-evaluated after Phase 1.*

| Constitution requirement | Compliance |
|---|---|
| Modular architecture | Memory policy, extraction, summaries, repositories, checkpoint, semantic index, retrieval, lifecycle, and RAG adapter are separated. |
| Memory governance | All memories require trusted tenant/user scope; long-term creation requires consent and policy eligibility; ordinary messages are not persisted durably by default. |
| Enterprise security | Every store operation and Qdrant filter enforces tenant/user/active-status/consent. Caller IDs cannot broaden scope. |
| Separation from enterprise knowledge | Dedicated PostgreSQL domain, Qdrant collection, payload types, and `MemoryContext` contract remain distinct from document retrieval and citations. |
| Source provenance | Every durable memory records source type/reference, version, category, consent/policy, and timestamps. |
| Deletion and retention | Deletion/revocation disables retrieval first and tracks structured, semantic, summary/checkpoint, and cache layers. |
| Agent reliability | Feature 005 receives only bounded, typed memory, never arbitrary state or document claims. |
| Observability | Safe lifecycle and access metrics are recorded without memory content, secrets, or unnecessary user data. |
| Testing | Isolation, consent, unintended-write, relevance, retention, deletion, checkpoint, and separation tests are release gates. |
| Maintainability | Pydantic contracts, typed repositories/services, migrations, provider abstractions, and reproducible setup are required. |

No justified violations are required.

## Project Structure

### Documentation (this feature)

```text
specs/006-user-memory/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── contracts/
    ├── api-contract.md
    └── memory-contracts.md
```

### Source Code (repository root)

```text
apps/backend/src/nexus/memory/
├── api/
├── config.py
├── schemas/
│   ├── records.py
│   ├── candidates.py
│   ├── policy.py
│   ├── retrieval.py
│   └── deletion.py
├── ports/
│   ├── checkpoint_store.py
│   ├── structured_store.py
│   ├── semantic_index.py
│   ├── embeddings.py
│   └── audit.py
├── checkpoint/
│   ├── langgraph.py
│   ├── namespace.py
│   └── expiration.py
├── policy/
│   ├── eligibility.py
│   ├── consent.py
│   └── retention.py
├── extraction/
│   ├── candidates.py
│   ├── promotion.py
│   └── redaction.py
├── summaries/
│   ├── service.py
│   └── versions.py
├── repositories/
│   ├── memories.py
│   ├── policies.py
│   ├── consent.py
│   └── deletions.py
├── semantic/
│   ├── qdrant.py
│   ├── filters.py
│   └── synchronization.py
├── services/
│   ├── writes.py
│   ├── review.py
│   ├── retrieval.py
│   ├── expiration.py
│   ├── deletion.py
│   └── rag_adapter.py
└── workers/
    ├── index_tasks.py
    ├── expiration_tasks.py
    └── deletion_tasks.py

apps/backend/tests/memory/
├── unit/
├── integration/
├── security/
└── regression/
```

**Structure Decision**: The memory service owns governance and synchronization. Feature 005
integrates through `rag_adapter`, not direct database or Qdrant access. A dedicated memory
Qdrant collection and payload schema prevent accidental mixing with enterprise chunks.

## Namespace and Access Strategy

Trusted namespaces are:

```text
checkpoint namespace: tenant/{tenant_id}/user/{user_id}/conversation/{conversation_id}
structured namespace:  tenant_id + user_id + stable memory_id
semantic namespace:    Qdrant tenant_id + user_id + memory_id + memory_version
```

IDs come only from authenticated membership, never browser-provided memory scope. Repository
methods require `MemoryScope` containing trusted tenant/user and authorized conversation where
applicable. Qdrant filters always include tenant, user, active state, consent/policy version,
and not-expired predicates.

LangGraph Store abstractions are used if the installed version supports durable namespace,
get/put/search, and lifecycle operations with the required scope; otherwise a `MemoryStore`
adapter implements the same local contract over PostgreSQL. Agent checkpoints use the LangGraph
checkpointer compatible with the installed version, with explicit TTL/cleanup.

## Memory Layers and Promotion

### Short-term state

- Checkpoint key is tenant/user/conversation plus run/thread identity.
- State contains bounded operational values, recent-message references, and summary references,
  not all raw history indefinitely.
- Checkpoints expire on configured inactivity and terminal retention rules.
- Conversation summaries are versioned and linked to message/run ranges; summary generation can
  refresh rather than append unbounded summaries.

### Long-term structured

- Extraction produces typed `MemoryCandidate` records only at explicit promotion boundaries.
- Eligibility requires category allow-list, consent, tenant policy, minimum stability,
  non-sensitive category checks, and confidence threshold.
- Default categories are preference and project context. Ordinary messages, secrets,
  credentials, ephemeral instructions, unsupported sensitive details, and document facts are
  rejected.
- PostgreSQL transaction creates a versioned active memory and outbox event for semantic
  indexing. No memory is exposed semantically until its PostgreSQL version is active and
  indexing confirms.

### Semantic

- A configurable embedding provider embeds the safe normalized memory statement and category.
- Qdrant points are deterministic per memory/version and use a dedicated collection.
- Retrieval applies tenant/user/active/consent/policy/expiry filters in Qdrant before ranking.
- Results resolve immediately to PostgreSQL authority and are dropped if update/delete policy
  changed after vector search.

## Conversation Summaries

Summarization triggers by bounded recent-turn/character thresholds or explicit conversation
pause. The summary includes a stable format, source message range/hash, workflow/conversation
version, generated timestamp, and redaction. It is not automatically a long-term personal
memory and cannot cite enterprise knowledge as personal truth.

## Retention and Deletion

Default eligible structured-memory retention is 90 days, overridden downward or by reviewed
tenant policy. Every memory has `expires_at` or an approved exception. Expiration workers mark
records invisible first, then remove Qdrant points, cache, and structured data according to
policy. Audit metadata is retained separately without memory content.

Deletion requests for one memory, conversation-derived memories, consent revocation, or all
tenant/user memories create an idempotent deletion workflow. Layers track:

1. Retrieval visibility/active revocation
2. Qdrant semantic points
3. Structured memories/versions
4. Eligible conversation summaries/checkpoints
5. Cache and outbox
6. Completion audit

The workflow reports complete only when all required layers succeed. Qdrant and checkpoint
cleanup retries use deterministic scope keys.

## RAG Integration

Feature 005's `memory_retriever` calls a typed `retrieve_for_run` service with trusted run
scope. The result is `MemoryContext` containing summary and ranked memory references, category,
source, and relevance, marked `non_evidence`.

Memory retrieval does not call enterprise retrieval adapters, does not contribute to RRF or
document fusion, and cannot populate citation/evidence IDs. The agent prompt labels personal
memory as conversational context and distinguishes it from selected source evidence.

## Phase 0 Research

See [research.md](./research.md) for decisions on LangGraph checkpoint/Store compatibility,
PostgreSQL authority, Qdrant separation, namespace strategy, promotion policy, summarization,
retention, and complete deletion. All planning decisions are resolved.

## Phase 1 Design

- Memory, consent, policy, summary, index, and deletion schema: [data-model.md](./data-model.md)
- Review/consent/retrieval/deletion HTTP contracts:
  [contracts/api-contract.md](./contracts/api-contract.md)
- Checkpoint, Store, extraction, semantic, lifecycle, and RAG contracts:
  [contracts/memory-contracts.md](./contracts/memory-contracts.md)
- Validation procedure: [quickstart.md](./quickstart.md)

### Post-design Constitution Check

The design passes all gates. PostgreSQL is authoritative, Qdrant is scoped and rebuildable,
checkpoint state is bounded, long-term promotion is opt-in and policy-eligible, memory never
enters enterprise retrieval/citations, and deletion covers every representation. User and
tenant filters are mandatory for every access path and retrieval result is revalidated.

## Complexity Tracking

No constitution violations or exception justifications are required.
