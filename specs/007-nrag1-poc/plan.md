# Implementation Plan: NRAG1 Personal RAG POC

**Branch**: `007-nrag1-poc` | **Date**: 2026-12-28 | **Spec**: [spec.md](./spec.md)

## Summary

NRAG1 is a short-build personal/workspace POC that visibly exercises the complete advanced RAG
path without enterprise-scale operations. A modular Python backend provides authenticated
single-owner ingestion, hybrid and graph retrieval, a bounded self-corrective LangGraph agent,
governed personal memory, and evaluation. A Next.js App Router frontend exposes the complete
demonstration flow.

The architecture uses PostgreSQL as the authority for metadata and memory, MinIO for source
objects, Redis/Celery for short-lived state and jobs, Qdrant for dense/sparse document vectors
and a separate semantic-memory collection, and Neo4j for source-backed graph assertions.
Docling, PaddleOCR, Whisper-compatible transcription, VLM, generation, embedding, and reranking
capabilities are adapters. POC defaults favor a visible end-to-end path over production tuning.

## Technical Context

**Language/Version**: Python 3.12+; TypeScript 5+ on current Node.js LTS

**Backend**: FastAPI; Pydantic 2.x; SQLAlchemy 2.x async; Alembic

**Primary Dependencies**: Celery, Redis, PostgreSQL driver, Docling, Unstructured, PaddleOCR, configurable
Whisper-compatible transcription, configurable vision/generation/embedding providers,
Qdrant client, Neo4j official driver/LangChain integration, LangGraph, BGE Reranker v2 M3
adapter, Argon2

**Frontend**: Next.js App Router, TypeScript, Tailwind CSS, shadcn/ui, typed API client

**Storage**: PostgreSQL for all authoritative metadata, LangGraph checkpoints/store where
compatible, and memory; MinIO/S3 for originals/artifacts; Redis for jobs/session/checking
transient state; Qdrant for document and memory vectors; Neo4j for graph assertions

**Testing**: pytest, Celery eager/integration modes, FastAPI API tests, Qdrant/Neo4j/PostgreSQL/
MinIO integration containers, frontend lint/type/component/e2e tests, versioned evaluation data

**Target Platform**: One developer workstation; Docker Compose dependencies; container-friendly
backend and worker; no Kubernetes, autoscaling, HA, or enterprise SSO

**Performance Goals**: Interactive answer in 8 seconds p95 for a documented small corpus;
8-12 final passages; normal file acknowledgement within 10 seconds excluding upload transfer;
demo suite under 30 minutes

**Constraints**: One primary owner/workspace; no cross-owner data; atomic document publication;
complete deletion; no raw model-generated SQL/Cypher/code/shell; maximum two retrieval retries;
maximum one answer-only regeneration; no generated/memory/graph text as citation

**Scale/Scope**: One local workspace, small fixture corpus, bounded source sizes, one Celery
worker class per processing profile, explicit adapters, and all advanced RAG capability
demonstrations

## Experimental Defaults

These are starting values, not production constants:

| Capability | POC default |
|---|---:|
| Upload limit | 100 MB per file |
| Audio/video duration | 30 minutes |
| Child chunk target/maximum | 700 / 1,200 tokens |
| Parent context | 2,500 tokens maximum |
| Dense candidates | 30 |
| Sparse candidates | 30 |
| HyDE candidates | 20 maximum |
| Expanded queries | 3 maximum |
| Rerank pool | 80 |
| Final passages | 10, allowed range 8-12 |
| Graph seed entities | 8 |
| Graph depth | 2 |
| Graph path/support limits | 50 paths, 30 source chunks |
| Retrieval refinements | 2 maximum |
| Answer regeneration | 1 maximum |
| Long-term memory retention | 90 days |
| Worker retries | 3 with bounded exponential backoff |

## Constitution Check

*GATE: Passed before Phase 0; rechecked after Phase 1 design.*

| Requirement | Plan compliance |
|---|---|
| Modular architecture | Backend is split into platform, auth, ingestion, chunking, retrieval, graph, agent, memory, evaluation, database, observability, and provider packages. |
| Security | Argon2 and opaque sessions; owner scope is enforced in API/service/repository and every store filter; active documents only; safe errors and audited sensitive actions. |
| File safety | MIME magic, extension, content parser, and bounded size/duration validation precede processing. |
| Ingestion reliability | Immutable source/version, resumable stage records, idempotent keys, stable chunk IDs, provider provenance, and one publication pointer. |
| Hybrid retrieval | Dense/sparse Qdrant searches share one owner filter; RRF, deduplication, parent expansion, reranking, and source diversity are independent stages. |
| Graph integrity | Every assertion has chunk publication support; Neo4j contribution is owner-scoped; no arbitrary Cypher. |
| Agent reliability | Pydantic LangGraph state, fixed nodes, typed routers, bounded two retrieval retries and one answer retry, abstention, grounding/citation gates. |
| Memory governance | Checkpoints are bounded; PostgreSQL is long-term authority; Qdrant memory is a separate collection; opt-in, review, expiry, and complete deletion. |
| Observability | Safe node/stage/provider timing, counts, usage, retries, traces, and evaluation metrics omit secrets and unnecessary content. |
| Frontend quality | Typed API contracts, protected routes, accessible states, citations and trace summaries without unauthorized data rendering. |
| Delivery discipline | Scope excludes enterprise RBAC administration, HA, Kubernetes, autoscaling, and production SSO while preserving every advanced subsystem. |

No justified violations are required.

## Project Structure

### Documentation

```text
specs/007-nrag1-poc/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── contracts/
    ├── api-contract.md
    ├── pipeline-contracts.md
    ├── retrieval-contracts.md
    ├── agent-contracts.md
    └── memory-frontend-contracts.md
```

### Repository layout

```text
apps/
├── backend/
│   ├── src/nexus/
│   │   ├── platform/          # config, health, errors, audit, observability
│   │   ├── auth/              # users, sessions, owner scope
│   │   ├── api/v1/            # thin FastAPI routes
│   │   ├── database/          # SQLAlchemy, unit of work, migrations registry
│   │   ├── providers/         # OCR, VLM, ASR, LLM, embedding, reranker protocols
│   │   ├── ingestion/         # validation, object store, jobs, parsers, publication
│   │   ├── chunking/          # normalization, structure/semantic split, stable IDs
│   │   ├── retrieval/         # planner, dense/sparse/RRF/HyDE/rerank/evidence
│   │   ├── graph/             # extraction, resolution, Neo4j, bounded traversal
│   │   ├── agent/             # LangGraph state, nodes, routers, traces
│   │   ├── memory/            # checkpoints, structured/semantic memory, lifecycle
│   │   ├── evaluation/        # fixtures, metrics, regression runs
│   │   └── main.py
│   ├── migrations/
│   └── tests/
│       ├── unit/
│       ├── integration/
│       ├── api/
│       ├── security/
│       ├── modalities/
│       ├── graph/
│       ├── agent/
│       └── evaluation/
└── frontend/
    ├── app/
    │   ├── (public)/sign-in/
    │   ├── (protected)/documents/
    │   ├── (protected)/chat/
    │   ├── (protected)/memory/
    │   └── (protected)/runs/
    ├── components/
    │   ├── auth/
    │   ├── upload/
    │   ├── chat/
    │   ├── citations/
    │   ├── traces/
    │   ├── memory/
    │   └── ui/
    ├── lib/{api,auth,contracts}/
    └── tests/

docker-compose.yml
.env.example
docs/{local-development.md,architecture/,evaluation/}
```

**Structure Decision**: A two-application layout keeps frontend and backend independently
testable. Domain modules never import provider implementations directly; dependency injection
selects adapters from configuration. Shared POC policy is in services/repositories rather than
routes or UI.

## Owner and Trust Model

The primary owner has one workspace. Optional secondary owners exist only as test fixtures.
Trusted owner/workspace IDs derive from the authenticated session and can never be supplied to
widen scope. Every PostgreSQL repository receives `OwnerScope`; Qdrant uses a common owner
payload filter; MinIO object keys are owner-prefix opaque IDs; Neo4j node/edge data and every
template parameter contain owner/workspace IDs; Redis and checkpoint keys include owner and
conversation.

Authentication uses Argon2 password hashes and opaque server-side sessions in Redis. Cookies are
HttpOnly, Secure, SameSite, and state-changing API calls require CSRF protection. Routes use
thin dependencies; services own permission checks, state transitions, and audit events.

## Ingestion Architecture

```text
upload -> validate -> MinIO original -> PostgreSQL job/run
 -> Docling/modality parser
 -> PaddleOCR / transcription / VLM enrichment
 -> canonical normalization
 -> structural split -> semantic split -> parent/child chunks
 -> embedding
 -> staged Qdrant points + staged Neo4j contribution
 -> completeness checks
 -> active-publication pointer commit
 -> cleanup prior version
```

The parser registry routes PDF/office/HTML/Markdown/text-like files through Unstructured or
Docling adapters and images/audio/video to specialized adapters. `PARSER_PROVIDER=auto` prefers
Unstructured when installed and falls back to Docling-compatible local parsing. OCR is PaddleOCR
by default. Whisper-compatible ASR and VLM/generation/
embedding providers are configuration-selected. The canonical adapter output is the only input
accepted by normalization.

Celery tasks carry IDs and trusted owner scope, never file bytes or browser-supplied storage
URLs. Stage results are keyed by source digest, pipeline fingerprint, stage, and idempotency
key. Redis holds delivery/leases only; PostgreSQL records durable progress. Retries resume
incomplete stages. Failed staging never changes the active publication.

## Retrieval Architecture

Feature 003 behavior is represented by a `RetrievalService`:

1. Build one owner/publication/permission/metadata filter.
2. Run dense and sparse Qdrant queries on named vectors with that exact filter.
3. Optionally add bounded query expansion and HyDE dense signals.
4. Fuse one-based ranks with RRF, starting at `k=60`.
5. Deduplicate stable chunk IDs and near-identical content.
6. Expand authorized parent context within limits.
7. Run BGE Reranker v2 M3 through `RerankerProvider`; fall back safely to fused rank.
8. Apply source diversity and select 8-12 evidence passages.
9. Emit timing/count/strategy diagnostics without raw query/hypothesis/source bodies.

HyDE is a signal-only passage. Original-query retrieval always runs. Graph evidence enters the
same RRF candidate pool as `graph` after its paths resolve to source chunks.

## Graph Architecture

Pydantic extraction schemas allow-list entities and relation types. Entity resolution is
conservative: exact/identifier/alias merge first, typed similarity second, and ambiguous
same-name/conflicting cases remain separate. Stable graph IDs include owner ID and canonical
identity. Neo4j stores contribution-scoped `SUPPORTED_BY` links to active source chunks and
publication IDs.

Graph retrieval uses:

- Query entity identification or entities from already owner-filtered vector passages
- Fixed allow-listed Cypher template registry
- Driver-bound parameters
- Depth/path/node/support/result limits
- Source permission revalidation before candidate creation

Models can emit structured entities and relationships but never Cypher. Graph contributions are
staged by document publication and activated only by a PostgreSQL pointer. Failed reprocessing
leaves the previous contribution active.

## Agent Architecture

LangGraph nodes and state match Feature 005:

```text
classify -> memory -> plan
 -> optional rewrite -> optional HyDE -> hybrid retrieval
 -> optional graph -> fusion -> parent expansion -> rerank -> document grade
 -> rewrite/retry if weak and retry_count < 2
 -> generate -> groundedness
 -> regenerate answer once at most, otherwise abstain
 -> citation validation -> final response
```

State identity, owner, conversation, and original question are immutable. Nodes return typed
state patches, never node names. The only citation-eligible type is an active source-backed
evidence chunk. HyDE, rewrites, memory, and graph relation text are non-evidence types.

`final_response` revalidates permissions, active publication, grounding, and citation-to-claim
support. It emits `answered`, `insufficient_evidence`, `cancelled`, or `failed_safe`.

## Memory Architecture

LangGraph checkpointing stores bounded short-term state under an owner/conversation namespace.
PostgreSQL is authoritative for consent, policy, summaries, structured memories, versions,
expiry, and deletion. A dedicated Qdrant memory collection stores semantic memory points with
mandatory owner, active, consent, and expiry filters.

Only explicit/stable preference or project context may be promoted after opt-in policy checks.
Ordinary messages, secrets, sensitive categories, and document facts are not promoted. Memory
returns as `MemoryContext(non_evidence=true)` to the agent and cannot enter RRF, selected
evidence, or citations.

## Frontend Architecture

The Next.js App Router shell provides:

- Public sign-in
- Protected documents/upload/status/retry/delete
- Chat and streaming-safe progress
- Citation drawer with source type and exact locations
- Retrieval/agent trace summary
- Memory review, correction, revocation, deletion
- Public/owner-safe health and configuration diagnostics

The client is generated or checked against OpenAPI. Server-side session checks and backend
authorization remain authoritative. UI controls mirror permissions but never replace them.

## POC Operations

Docker Compose runs PostgreSQL, Redis, MinIO, Qdrant, and Neo4j. Backend API, Celery worker, and
Next.js app run through documented project commands for faster iteration. An optional Compose
profile may containerize applications later, but is not required.

Readiness checks database, Redis, MinIO, Qdrant, and Neo4j with bounded timeouts. Configuration
starts from `.env.example` placeholders. Migrations are Alembic for PostgreSQL and explicit
versioned setup manifests for Qdrant/Neo4j. Reset instructions clearly distinguish disposable
local data from preservation.

## Phase 0 Research

See [research.md](./research.md) for provider, stack, publication, retrieval, graph, agent,
memory, frontend, and local-operations decisions. All Phase 0 decisions are resolved.

## Phase 1 Design

- Canonical relational, ingestion, chunk, vector, graph, agent, memory, and trace models:
  [data-model.md](./data-model.md)
- HTTP and frontend contract: [contracts/api-contract.md](./contracts/api-contract.md)
- Ingestion/provider/chunking contracts:
  [contracts/pipeline-contracts.md](./contracts/pipeline-contracts.md)
- Retrieval/graph contracts:
  [contracts/retrieval-contracts.md](./contracts/retrieval-contracts.md)
- LangGraph node/routing contracts:
  [contracts/agent-contracts.md](./contracts/agent-contracts.md)
- Memory and frontend contracts:
  [contracts/memory-frontend-contracts.md](./contracts/memory-frontend-contracts.md)
- Validation guide: [quickstart.md](./quickstart.md)

### Post-design Constitution Check

The detailed design passes all applicable gates. Every external store carries owner scope;
every document index is atomically published; every graph fact resolves to evidence; only
source chunks can be cited; memory is separate from evidence; retries and recursion are
bounded; all providers are replaceable; deletion covers originals, vectors, graph, chunks, and
memory; and POC exclusions do not weaken basic security.

## Complexity Tracking

No constitution violations or exception justifications are required.
