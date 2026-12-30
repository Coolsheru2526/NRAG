# Quickstart: User and Conversation Memory Validation

## Prerequisites

- Features 001 and 005 operational
- PostgreSQL migrations and LangGraph-compatible checkpointer
- Dedicated Qdrant memory collection
- Configured embedding provider
- Test tenant/user policies and consent fixtures

## 1. Configure

Set safe checkpoint TTL, summary limits, memory categories, relevance threshold, candidate
limit, 90-day default retention, and tenant/user Qdrant collection filters. Keep memory and
enterprise document collection names distinct.

## 2. Migrate and start

```powershell
uv run alembic upgrade head
docker compose up -d postgres qdrant
uv run uvicorn nexus.main:app --reload
```

Expected: memory policy/consent/record/outbox/deletion tables exist; the dedicated Qdrant
collection and payload indexes exist; no enterprise chunks are written there.

## 3. Validate checkpoint summary behavior

Run a multi-turn agent conversation, interrupt/resume, and exceed the summary threshold.

Expected: state resumes from a trusted tenant/user/conversation checkpoint, summary is bounded,
source range/version is recorded, and ordinary messages do not create structured/Qdrant
memories.

## 4. Validate promotion policy

Submit:

- stable preference
- stable project context
- transient instruction
- ordinary message
- credential-like or sensitive text
- document-derived fact

Under consent and allowed policy, only eligible preference/project context is promoted.
Without consent or under disallowed policy, no durable or semantic write occurs.

## 5. Validate user and tenant isolation

Create matching memories for two users and two tenants. Attempt list, read, correct, delete,
retrieve, and checkpoint access by ID and semantic similarity.

Expected: 100% own-scope success; every cross-user/cross-tenant operation is non-disclosing
denial with no state change.

## 6. Validate semantic synchronization

Create, update, supersede, expire, and delete memories while injecting Qdrant sync failures.

Expected: PostgreSQL remains authoritative, outbox retries converge, stale points are excluded,
and exactly one semantic representation points to the active structured version.

## 7. Validate retention and deletion

Age records beyond retention. Then delete:

- one memory
- one conversation's governed memory/checkpoints
- all tenant/user memory
- all memory after consent revocation

Inject failure in Qdrant, checkpoint, cache, and PostgreSQL layers. Expected: retrieval
visibility is revoked first; retries remove remaining data only; complete state requires all
layers.

## 8. Validate RAG separation

Ask a user-context question with matching memory and document sources.

Expected: Feature 005 receives `memory_non_evidence` separately from evidence; memory cannot
appear in citation IDs or document RRF; no memory is embedded into the enterprise collection.

## 9. Run tests

```powershell
uv run pytest tests\memory
uv run pytest tests\memory\security
uv run pytest tests\memory\integration
uv run ruff check
uv run alembic check
```

Expected: isolation, consent, unintended-write, relevance, retention, deletion, and RAG
separation tests pass. Cross-user leakage and stale deletion retrieval block completion.
