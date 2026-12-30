# Tasks: NRAG1 Personal RAG POC

**Input**: Design documents from `/specs/007-nrag1-poc/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md,
and checklists/requirements.md

**Tests**: Required. Write story-specific tests before each corresponding implementation slice
and observe the initial failure.

**Organization**: Tasks are grouped by user story so each slice is independently testable after
the shared foundation.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize the smallest local stack that demonstrates every NRAG1 subsystem.

- [X] T001 Create the planned backend, frontend, docs, test, and migration package tree in `apps/`; completion: every module path in plan.md exists with a package marker and no Features 001-006 files are changed.
- [X] T002 [P] Initialize Python 3.12 dependencies for FastAPI, Pydantic 2, SQLAlchemy 2, Alembic, Celery, Redis, PostgreSQL, Argon2, LangGraph, Qdrant, Neo4j, and provider clients in `apps/backend/pyproject.toml`; completion: dependencies resolve and lock without enterprise infrastructure packages.
- [X] T003 [P] Configure Python lint, format, type, pytest, coverage, and test-marker commands in `apps/backend/pyproject.toml`; completion: all commands run on an empty baseline.
- [X] T004 [P] Initialize Next.js App Router, TypeScript, Tailwind CSS, shadcn/ui, test, and e2e dependencies in `apps/frontend/package.json`; completion: install, dev, lint, typecheck, and test scripts resolve.
- [X] T005 [P] Create PostgreSQL, Redis, MinIO, Qdrant, and Neo4j services with health checks and local volumes in `docker-compose.yml`; completion: all five services become healthy without production credentials.
- [X] T006 [P] Create placeholder-only application, provider, session, database, storage, graph, and evaluation settings in `.env.example`; completion: every required setting is named while no active secret is present.
- [X] T007 [P] Ignore Python/Node caches, build output, local environment files, provider caches, coverage, and test data in `.gitignore`; completion: all generated and secret-bearing local artifacts are ignored.
- [X] T008 [P] Add minimal editor/runtime/toolchain defaults for Python 3.12 and current Node LTS in `.python-version` and `.nvmrc`; completion: local tools can select the documented runtime versions.
- [X] T009 [P] Create versioned POC fixture and evaluation directories with a README in `apps/backend/tests/evaluation/`; completion: fixture manifests and result formats have a stable home.
- [X] T010 [P] Create the local startup, test, shutdown, and reset guide skeleton in `docs/local-development.md`; completion: sections correspond to quickstart.md without implementation duplication.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Establish security, persistence, jobs, providers, safe contracts, and test isolation.

**CRITICAL**: No story task starts until this phase passes.

- [X] T011 Implement typed centralized configuration with validated POC upload, chunk, retrieval, graph, agent, memory, timeout, and provider limits in `apps/backend/src/nexus/platform/config.py`; completion: invalid or missing settings fail explicitly at startup.
- [X] T012 [P] Implement async SQLAlchemy engine/session and request transaction unit of work in `apps/backend/src/nexus/database/session.py`; completion: commit, rollback, close, and retry behavior is deterministic.
- [X] T013 [P] Implement SQLAlchemy base, UUID, UTC timestamp, owner scope, version, and enum helpers in `apps/backend/src/nexus/database/base.py`; completion: all models share canonical mapping primitives.
- [X] T014 [P] Implement trusted `OwnerScope` construction and validation from authenticated context in `apps/backend/src/nexus/auth/scope.py`; completion: missing or caller-forged owner/workspace values cannot produce a valid scope.
- [X] T015 [P] Implement Argon2 hashing and verification in `apps/backend/src/nexus/auth/passwords.py`; completion: passwords are salted/hashed, parameterized, and never serialized.
- [X] T016 Implement opaque Redis session create/load/rotate/revoke logic with hashed tokens and TTL in `apps/backend/src/nexus/auth/sessions.py` citing `data-model.md` `Session.token_hash`, `Session.user_id`, `Session.workspace_id`, `Session.expires_at`, and `Session.security_version`; completion: raw tokens and expired/revoked sessions are never accepted.
- [X] T017 [P] Implement Redis client lifecycle, Redis health, rate-limit, and transient-key helpers in `apps/backend/src/nexus/platform/redis.py`; completion: Redis failure is explicit with no silent fallback.
- [X] T018 [P] Implement Cookie/CSRF/session dependencies and safe 401/403 behavior in `apps/backend/src/nexus/api/dependencies/auth.py`; completion: protected routes derive owner scope only from trusted sessions.
- [X] T019 [P] Implement common success, list, error, progress, and health Pydantic envelopes in `apps/backend/src/nexus/api/schemas.py`; completion: contracts/api-contract.md shapes serialize without internal details.
- [X] T020 [P] Implement safe exception, validation, conflict, rate-limit, and dependency-failure handlers in `apps/backend/src/nexus/api/errors.py`; completion: responses contain stable codes and never secrets, stack traces, or raw provider bodies.
- [X] T021 [P] Implement request IDs, safe structured trace events, redaction, and duration helpers in `apps/backend/src/nexus/platform/observability.py`; completion: trace output excludes source, memory, HyDE, prompts, credentials, and exception bodies.
- [X] T022 [P] Implement audit event schema, redaction policy, append-only service, and repository port in `apps/backend/src/nexus/platform/audit.py` citing `data-model.md` `AuditEvent.actor`, `AuditEvent.owner_id`, `AuditEvent.workspace_id`, `AuditEvent.action`, `AuditEvent.target`, `AuditEvent.outcome`, `AuditEvent.safe_reason`, `AuditEvent.safe_context`, `AuditEvent.trace_id`, and `AuditEvent.occurred_at`; completion: sensitive actions can emit safe events without source, memory, or message bodies.
- [X] T023 Initialize Alembic with async metadata loading in `apps/backend/migrations/env.py`; completion: `alembic check` recognizes registered models and the configured database.
- [X] T024 Configure Celery with Redis broker/result/lease and bounded retry/backoff in `apps/backend/src/nexus/platform/celery_app.py`; completion: worker startup is explicit and transient state does not replace PostgreSQL authority.
- [X] T025 [P] Define provider protocols and dependency injection registry for OCR, VLM, transcription, generation, embedding, reranking, and extraction in `apps/backend/src/nexus/providers/protocols.py`; completion: domain code imports protocols only.
- [X] T026 [P] Define provider configuration fingerprint, usage, timeout, and safe error schemas in `apps/backend/src/nexus/providers/models.py`; completion: provider identity/version/budget can be persisted without secrets.
- [X] T027 [P] Implement PostgreSQL-Qdrant-Neo4j-MinIO safe client factories and bounded health probes in `apps/backend/src/nexus/platform/clients.py`; completion: all clients derive endpoints from configuration and expose no credential details.
- [X] T028 Create the FastAPI application, CORS, middleware, exception handlers, and `/api/v1` router in `apps/backend/src/nexus/main.py`; completion: all foundational routes/dependencies start without application-domain implementation.
- [X] T029 [P] Create shared backend unit/API/security fixtures for owner scopes, clean PostgreSQL, Redis namespace, mocked providers, and API client in `apps/backend/tests/conftest.py`; completion: tests are isolated and deterministic.
- [X] T030 [P] Create secondary-owner and cross-owner fixture utilities in `apps/backend/tests/security/owner_fixtures.py`; completion: every security suite can request two owners without production multi-tenant administration.
- [X] T031 [P] Create store contract fakes for PostgreSQL repositories, Qdrant, Neo4j, MinIO, Redis, and providers in `apps/backend/tests/fakes/`; completion: each fake implements the same typed port and records scope/filter inputs.
- [X] T032 [P] Create frontend typed principal, envelope, error, pagination, and progress contracts in `apps/frontend/lib/contracts/platform.ts`; completion: strict TypeScript compilation matches contracts/api-contract.md.
- [X] T033 [P] Create frontend credentialed API client, CSRF propagation, and safe error mapper in `apps/frontend/lib/api/client.ts`; completion: 401 and common errors are normalized without storing tokens.
- [X] T034 [P] Create backend contract tests for owner scope, response envelopes, CSRF, safe errors, and provider fingerprints in `apps/backend/tests/unit/test_foundation_contracts.py`; completion: these tests fail before T014-T027 and pass afterward.
- [X] T035 Run foundation migration/bootstrap smoke checks in `apps/backend/tests/integration/test_foundation.py`; completion: API, database, Redis, and mocked external clients start and stop cleanly.

**Checkpoint**: Security, persistence primitives, jobs, providers, safe API contracts, and test
fixtures are complete.

---

## Phase 3: User Story 1 - Ingest a multimodal personal knowledge base (Priority: P1) MVP

**Goal**: Demonstrate safe upload-to-publication with multimodal processing, stable chunks,
provenance, retries, reprocessing, and complete deletion.

**Independent Test**: Upload one text/document, image/scan, and short audio/video fixture;
verify validation, stage progress, atomic publication, failed-run invisibility, idempotent
retry/reprocess, and deletion across MinIO/Qdrant/Neo4j/PostgreSQL.

### Tests

- [X] T036 [P] [US1] Create upload validation fixtures and tests for extension/MIME/magic/size/content mismatch in `apps/backend/tests/security/test_upload_validation.py`; completion: every invalid fixture is rejected before storage.
- [X] T037 [P] [US1] Create modality fixture tests for PDF/office/tabular/image/audio/video parsing and provenance in `apps/backend/tests/modalities/test_ingestion_modalities.py`; completion: each supported fixture has expected structured locations and initially fails.
- [X] T038 [P] [US1] Create idempotency, retry, state-machine, and duplicate-publication tests in `apps/backend/tests/ingestion/test_job_state.py`; completion: repeated delivery and state transitions are fully exercised.
- [X] T039 [P] [US1] Create atomic publication and rollback tests in `apps/backend/tests/integration/test_publication.py`; completion: failed staging never activates a source and old publication survives failed reprocessing.
- [X] T040 [P] [US1] Create deletion-layer tests for MinIO, Qdrant, Neo4j, chunks, artifacts, and metadata in `apps/backend/tests/security/test_source_deletion.py`; completion: partial failure remains incomplete and retries only remaining layers.
- [X] T041 [P] [US1] Create owner-isolation API/repository/storage tests in `apps/backend/tests/security/test_ingestion_owner_isolation.py`; completion: secondary owner cannot read, retry, reprocess, delete, or infer another owner's source.

### Data and migrations

- [X] T042 [P] [US1] Implement User/Session domain fields in `apps/backend/src/nexus/auth/models.py` citing `data-model.md` `User.id`, `User.email`, `User.password_hash`, `User.display_name`, `User.status`; completion: all cited field rules are enforced.
- [X] T043 [P] [US1] Implement SourceObject metadata in `apps/backend/src/nexus/ingestion/models.py` citing `data-model.md` `SourceObject.id`, `SourceObject.owner_id`, `SourceObject.workspace_id`, `SourceObject.document_id`, `SourceObject.object_key`, `SourceObject.original_filename`, `SourceObject.detected_mime`, `SourceObject.byte_size`, `SourceObject.content_digest`, `SourceObject.status`, `SourceObject.deletion_state`; completion: all cited constraints are modeled and cross-owner access is impossible through repositories.
- [X] T044 [P] [US1] Implement PipelineVersion metadata in `apps/backend/src/nexus/ingestion/models.py` citing `data-model.md` `PipelineVersion.id`, `PipelineVersion.parser_version`, `PipelineVersion.ocr_version`, `PipelineVersion.vlm_version`, `PipelineVersion.transcription_version`, `PipelineVersion.embedding_version`, `PipelineVersion.chunking_version`, `PipelineVersion.schema_version`, `PipelineVersion.fingerprint`; completion: immutable provider versions and fingerprint are enforced.
- [X] T045 [P] [US1] Implement IngestionRun and stage-state fields in `apps/backend/src/nexus/ingestion/models.py` citing `data-model.md` `IngestionRun.id`, `IngestionRun.owner_id`, `IngestionRun.workspace_id`, `IngestionRun.document_id`, `IngestionRun.source_id`, `IngestionRun.pipeline_fingerprint`, `IngestionRun.idempotency_key`, `IngestionRun.state`, `IngestionRun.current_stage`, `IngestionRun.attempt`, `IngestionRun.expected_items`, `IngestionRun.completed_items`, `IngestionRun.safe_error`, `IngestionRun.started_at`, `IngestionRun.completed_at`; completion: state/counter/time rules and optimistic versioning are enforced.
- [X] T046 [P] [US1] Implement Publication visibility fields in `apps/backend/src/nexus/ingestion/models.py` citing `data-model.md` `Publication.id`, `Publication.owner_id`, `Publication.document_id`, `Publication.run_id`, `Publication.pipeline_id`, `Publication.state`, `Publication.expected_point_count`, `Publication.actual_point_count`, `Publication.manifest_digest`, `Publication.published_at`; completion: staging/published/rollback states and required manifest checks are enforced.
- [X] T047 [P] [US1] Implement CanonicalBlock schema and location fields in `apps/backend/src/nexus/ingestion/schemas.py` citing `data-model.md` `CanonicalBlock.stable_id`, `CanonicalBlock.kind`, `CanonicalBlock.text`, `CanonicalBlock.reading_order`, `CanonicalBlock.structure_path`, `CanonicalBlock.parent_block_id`, `CanonicalBlock.page`, `CanonicalBlock.slide`, `CanonicalBlock.sheet`, `CanonicalBlock.cell_range`, `CanonicalBlock.bbox`, `CanonicalBlock.image_region`, `CanonicalBlock.track`, `CanonicalBlock.start_ms`, `CanonicalBlock.end_ms`, `CanonicalBlock.provider`; completion: validated canonical output preserves available locations without fabrication.
- [X] T048 [P] [US1] Implement ParentChunk fields in `apps/backend/src/nexus/chunking/models.py` citing `data-model.md` `ParentChunk.id`, `ParentChunk.owner_id`, `ParentChunk.document_id`, `ParentChunk.run_id`, `ParentChunk.structure_path`, `ParentChunk.context`, `ParentChunk.block_ids`, `ParentChunk.location_range`, `ParentChunk.pipeline_version`; completion: parent identity/context/provenance rules are enforced.
- [X] T049 [P] [US1] Implement ChildChunk fields in `apps/backend/src/nexus/chunking/models.py` citing `data-model.md` `ChildChunk.id`, `ChildChunk.owner_id`, `ChildChunk.document_id`, `ChildChunk.run_id`, `ChildChunk.publication_id`, `ChildChunk.parent_id`, `ChildChunk.text`, `ChildChunk.parent_context`, `ChildChunk.content_hash`, `ChildChunk.source_block_ids`, `ChildChunk.location`, `ChildChunk.permission_scope`, `ChildChunk.embedding_fingerprint`; completion: all cited source, parent, permission, and provider constraints are enforced.
- [X] T050 [US1] Add users, sources, pipeline versions, runs, publications, canonical/chunk metadata, deletion workflow, and audit tables in `apps/backend/migrations/versions/0001_nrag1_poc.py`; completion: Alembic upgrades from empty, downgrades, and upgrades without manual edits.

### Storage, processing, and publication

- [X] T051 [P] [US1] Implement MinIO/S3 object-store port and private owner-key adapter in `apps/backend/src/nexus/ingestion/storage.py`; completion: put/get/verify/delete use opaque owner-scoped keys and no browser gets broad credentials.
- [X] T052 [P] [US1] Implement extension, MIME, magic-byte, content-parser, archive, size, and duration validation in `apps/backend/src/nexus/ingestion/validation.py`; completion: POC limits and invalid/disguised/active-content cases are rejected before storage.
- [X] T053 [P] [US1] Implement Unstructured and Docling-compatible parser adapters and modality routing in `apps/backend/src/nexus/ingestion/parsing.py`; completion: PDF/office/HTML/Markdown/table fixtures emit canonical blocks with source locations and safe fallback.
- [X] T054 [P] [US1] Implement PaddleOCR provider adapter and scan-image fallback in `apps/backend/src/nexus/providers/ocr/paddleocr.py`; completion: text, confidence, bbox, and provider provenance validate through the OCR protocol.
- [X] T055 [P] [US1] Implement configurable Whisper-compatible transcription adapter in `apps/backend/src/nexus/providers/transcription/whisper_compatible.py`; completion: timestamped segments and provider identity validate for audio/video fixtures.
- [X] T056 [P] [US1] Implement configurable VLM visual-description adapter in `apps/backend/src/nexus/providers/vision/configurable.py`; completion: structured descriptions are tied to image/location and no model output becomes executable behavior.
- [X] T057 [P] [US1] Implement configurable embedding adapter with dimension/batch validation in `apps/backend/src/nexus/providers/embedding/configurable.py`; completion: exactly one validated vector is returned per chunk.
- [X] T058 [US1] Implement parser output normalization and reading-order preservation in `apps/backend/src/nexus/ingestion/normalization.py`; completion: all adapters converge to the canonical schema without parser-specific fields.
- [X] T059 [US1] Implement deterministic stable IDs for blocks, parents, children, and publications in `apps/backend/src/nexus/chunking/identifiers.py`; completion: unchanged source/pipeline produces identical IDs across retries.
- [X] T060 [US1] Implement structure-first parent chunking and bounded semantic child splitting in `apps/backend/src/nexus/chunking/service.py`; completion: headings/tables/code-like/short units remain coherent within POC 700/1200-token defaults.
- [X] T061 [US1] Implement source, run, publication, stage, parent, child repositories with mandatory owner scope in `apps/backend/src/nexus/ingestion/repositories.py`; completion: every query includes owner/workspace and stable ordering.
- [X] T062 [US1] Implement resumable ingestion stage orchestration and state transitions in `apps/backend/src/nexus/ingestion/services.py`; completion: retries resume incomplete stages and cannot activate partial results.
- [X] T063 [US1] Implement Qdrant staging-point adapter and document collection payload schema in `apps/backend/src/nexus/ingestion/indexer.py` citing `data-model.md` `QdrantDocumentPayload.owner_id`, `QdrantDocumentPayload.workspace_id`, `QdrantDocumentPayload.document_id`, `QdrantDocumentPayload.publication_id`, `QdrantDocumentPayload.active_publication`, `QdrantDocumentPayload.chunk_id`, `QdrantDocumentPayload.parent_id`, `QdrantDocumentPayload.source_id`, `QdrantDocumentPayload.source_ref`, `QdrantDocumentPayload.permission_key`, `QdrantDocumentPayload.acl_version`, `QdrantDocumentPayload.source_type`, `QdrantDocumentPayload.content_type`, `QdrantDocumentPayload.location`, `QdrantDocumentPayload.pipeline_fingerprint`, and `QdrantDocumentPayload.embedding_fingerprint`; completion: named dense/sparse vectors and all required owner/publication payload are written with `active=false`.
- [X] T064 [US1] Implement sparse/BM25-compatible weight generation for published chunks in `apps/backend/src/nexus/ingestion/sparse.py`; completion: each child receives validated sparse terms/weights and POC configuration.
- [X] T065 [US1] Implement staging completeness, Qdrant count, payload, and provider-fingerprint validation in `apps/backend/src/nexus/ingestion/publication.py`; completion: a publish transaction fails closed on any mismatch.
- [X] T066 [US1] Implement atomic active-publication pointer switch and stale publication cleanup in `apps/backend/src/nexus/ingestion/publication.py`; completion: old publication remains active until the new manifest is complete.
- [X] T067 [US1] Implement Celery upload-validation, parse/enrich, chunk/embed/index, publication, cleanup, and deletion tasks in `apps/backend/src/nexus/ingestion/tasks.py`; completion: tasks carry IDs/scope only and use bounded retries.
- [X] T068 [US1] Implement reprocess and failed-run retry orchestration in `apps/backend/src/nexus/ingestion/reprocess.py`; completion: a prior publication survives a failed replacement and completed stages are not duplicated.
- [X] T069 [US1] Implement source deletion workflow across visibility, Qdrant, Neo4j contribution, chunks, MinIO, artifacts, metadata, and cache in `apps/backend/src/nexus/ingestion/deletion.py`; completion: visibility is revoked first and all registered layers report completion or failure.
- [X] T070 [US1] Implement upload, document, job, retry, reprocess, and delete endpoints in `apps/backend/src/nexus/api/v1/documents.py`; completion: API contract, 202/409/413/415/422 handling, and audit outcomes match the design.
- [X] T071 [US1] Validate US1 ingestion, modality, publication, deletion, and owner-isolation suites in `apps/backend/tests/modalities/test_ingestion_modalities.py`; completion: T036-T041 pass and failed/partial runs are never retrievable.

**Checkpoint**: Multimodal ingestion and publication are independently demonstrable.

---

## Phase 4: User Story 2 - Retrieve evidence with hybrid and graph signals (Priority: P1)

**Goal**: Demonstrate dense/sparse/HyDE/expansion/graph retrieval, RRF, parent expansion,
deduplication, diversity, reranking, and source-backed graph evidence.

**Independent Test**: Run exact, paraphrase, duplicate, cross-modal, and multi-hop fixtures;
compare dense/sparse/hybrid/HyDE/graph/rerank profiles; verify owner filters, stable provenance,
and 8-12 final passages.

### Tests

- [X] T072 [P] [US2] Create permission-filter equivalence and owner-isolation tests for every Qdrant signal in `apps/backend/tests/security/test_retrieval_filters.py`; completion: dense, sparse, HyDE, expansion, and graph support use the same mandatory owner/publication filter.
- [X] T073 [P] [US2] Create RRF, stable-ID deduplication, tie-break, and diversity unit tests in `apps/backend/tests/unit/test_retrieval_fusion.py`; completion: one-based rank fusion is deterministic at POC defaults.
- [X] T074 [P] [US2] Create query planner/HyDE/expansion bypass and degraded-fallback tests in `apps/backend/tests/unit/test_query_planning.py`; completion: original query always runs and generated signals cannot become evidence.
- [X] T075 [P] [US2] Create parent-expansion and provenance tests in `apps/backend/tests/unit/test_parent_expansion.py`; completion: mismatched owner/publication/parent candidates fail closed.
- [X] T076 [P] [US2] Create BGE reranker adapter and fallback tests in `apps/backend/tests/integration/test_reranker.py`; completion: valid scores, batching, timeout, and fused fallback behavior are proven.
- [X] T077 [P] [US2] Create Neo4j schema, entity-resolution, duplicate, and provenance tests in `apps/backend/tests/graph/test_graph_build.py`; completion: valid assertions require source support and ambiguous same-name nodes are not auto-merged.
- [X] T078 [P] [US2] Create bounded traversal, Cypher allowlist/injection, and cross-owner graph tests in `apps/backend/tests/security/test_graph_safety.py`; completion: raw query/label/relationship/depth injection is rejected.
- [X] T079 [P] [US2] Create multi-hop source-resolution and graph/vector merge regression tests in `apps/backend/tests/graph/test_graph_retrieval.py`; completion: graph paths yield authorized chunks and duplicate chunks merge.

### Qdrant hybrid retrieval

- [X] T080 [P] [US2] Implement RetrievalPlan and typed query-signal schemas in `apps/backend/src/nexus/retrieval/schemas.py` citing `data-model.md` `RetrievalPlan.configuration_version`, `RetrievalPlan.dense_limit`, `RetrievalPlan.sparse_limit`, `RetrievalPlan.hyde_limit`, `RetrievalPlan.expansion_limit`, `RetrievalPlan.graph_enabled`, `RetrievalPlan.owner_filter_fingerprint`; completion: POC limits and signal booleans validate.
- [X] T081 [P] [US2] Implement Candidate and EvidenceChunk contracts in `apps/backend/src/nexus/retrieval/models.py` citing `data-model.md` `Candidate.stable_chunk_id`, `Candidate.document_id`, `Candidate.publication_id`, `Candidate.parent_id`, `Candidate.source_ref`, `Candidate.location`, `Candidate.owner_id`, `Candidate.signal`, `Candidate.rank`, `Candidate.score`, `EvidenceChunk.citation_key`; completion: non-evidence types cannot serialize as citations.
- [X] T082 [US2] Implement canonical Qdrant owner/publication/permission/metadata filter builder in `apps/backend/src/nexus/retrieval/filters.py`; completion: one immutable filter fingerprint is consumed by every retrieval signal.
- [X] T083 [P] [US2] Implement dense named-vector search adapter in `apps/backend/src/nexus/retrieval/dense.py`; completion: configured embedding and mandatory filter return bounded candidates.
- [X] T084 [P] [US2] Implement sparse/BM25-compatible Qdrant search adapter in `apps/backend/src/nexus/retrieval/sparse.py`; completion: sparse terms/weights and mandatory filter return bounded candidates.
- [X] T085 [P] [US2] Implement query planner, simple-query HyDE bypass, and bounded expansion decisions in `apps/backend/src/nexus/retrieval/planner.py`; completion: experimental 30/30/20/3/80 defaults are used from configuration.
- [X] T086 [P] [US2] Implement configurable HyDE provider adapter and signal wrapper in `apps/backend/src/nexus/retrieval/hyde.py`; completion: generated text is used only for an additional dense search and is never an evidence object.
- [X] T087 [P] [US2] Implement bounded multi-query expansion adapter in `apps/backend/src/nexus/retrieval/expansion.py`; completion: variants are bounded/deduplicated and original query remains an independent signal.
- [X] T088 [US2] Implement one-based RRF fusion and stable-ID contribution aggregation in `apps/backend/src/nexus/retrieval/fusion.py`; completion: `k=60` is configurable and equal inputs produce deterministic ties.
- [X] T089 [US2] Implement exact and near-duplicate removal in `apps/backend/src/nexus/retrieval/deduplication.py`; completion: no stable chunk repeats and strongest safe provenance is retained.
- [X] T090 [US2] Implement authorized parent expansion and stale/cross-publication rejection in `apps/backend/src/nexus/retrieval/parents.py`; completion: parent text/context stays within the 2,500-token POC limit.
- [X] T091 [US2] Implement BGE Reranker v2 M3 adapter behind `RerankerProvider` in `apps/backend/src/nexus/providers/reranking/bge_m3_v2.py`; completion: validation, timeout, batch, and provider metadata match contracts.
- [X] T092 [US2] Implement source/document diversity and compact 8-12 passage selector in `apps/backend/src/nexus/retrieval/selection.py`; completion: configured caps are deterministic and evidence limits always hold.
- [X] T093 [US2] Implement safe retrieval timing/count/strategy diagnostics in `apps/backend/src/nexus/retrieval/traces.py`; completion: diagnostics omit raw query, HyDE, source, vectors, and exception bodies.

### Graph extraction and retrieval

- [X] T094 [P] [US2] Implement allow-listed EntityMention and RelationshipAssertion schemas in `apps/backend/src/nexus/graph/schemas.py` citing `data-model.md` `EntityMention.id`, `EntityMention.owner_id`, `EntityMention.type`, `EntityMention.surface_form`, `EntityMention.normalized_form`, `EntityMention.aliases`, `EntityMention.attributes`, `EntityMention.confidence`, `EntityMention.chunk_id`, `EntityMention.publication_id`, `RelationshipAssertion.id`, `RelationshipAssertion.subject_id`, `RelationshipAssertion.object_id`, `RelationshipAssertion.type`, `RelationshipAssertion.evidence_span`, `RelationshipAssertion.contribution_id`; completion: unknown enum/fields and missing support are rejected.
- [X] T095 [P] [US2] Implement canonical entity, GraphContribution, and SupportEdge fields in `apps/backend/src/nexus/graph/models.py` citing `data-model.md` `CanonicalEntity.id`, `CanonicalEntity.owner_id`, `CanonicalEntity.type`, `CanonicalEntity.canonical_name`, `CanonicalEntity.aliases`, `CanonicalEntity.resolution_version`, `CanonicalEntity.active_support_state`, `GraphContribution.id`, `GraphContribution.owner_id`, `GraphContribution.document_id`, `GraphContribution.publication_id`, `GraphContribution.schema_version`, `GraphContribution.state`, `SupportEdge.chunk_id`, `SupportEdge.publication_id`, and `SupportEdge.active`; completion: every assertion is tied to active owner-scoped identity, contribution, and source.
- [X] T096 [US2] Implement PostgreSQL graph-run and active-contribution-pointer metadata plus migration in `apps/backend/src/nexus/graph/state.py` and `apps/backend/migrations/versions/0002_nrag1_graph.py`; completion: failed staging cannot become visible and migration is reversible.
- [X] T097 [US2] Implement Pydantic structured graph extraction adapter and validation service in `apps/backend/src/nexus/graph/extraction.py`; completion: the model may emit entities/relations but never Cypher or owner scope.
- [X] T098 [US2] Implement conservative owner-scoped entity resolution with exact/identifier/alias/similarity rules in `apps/backend/src/nexus/graph/resolution.py`; completion: conflicts remain separate and ambiguous decisions are recorded.
- [X] T099 [US2] Implement Neo4j constraint/bootstrap manifest and official driver/LangChain adapter boundary in `apps/backend/src/nexus/graph/neo4j.py`; completion: composite owner identities/indexes exist and no model-driven graph query interface is exposed.
- [X] T100 [US2] Implement allow-listed parameterized Cypher template registry for stage/activate/seed/traverse/support/delete in `apps/backend/src/nexus/graph/templates.py`; completion: labels, relation/property names, owner, and depth cannot come from raw input.
- [X] T101 [US2] Implement staged graph contribution write/publication/cleanup service in `apps/backend/src/nexus/graph/publication.py`; completion: successful graph contribution activates with document publication and failed work remains invisible.
- [X] T102 [US2] Implement owner/entity seed matching and bounded traversal to configured 8 seeds, depth 2, 50 paths, and 30 support chunks in `apps/backend/src/nexus/graph/traversal.py`; completion: bounds and truncation are recorded and cycles terminate.
- [X] T103 [US2] Implement source-chunk evidence resolution and final permission revalidation for graph paths in `apps/backend/src/nexus/graph/evidence.py`; completion: unsupported/unauthorized paths are excluded.
- [X] T104 [US2] Integrate graph candidates into normal retrieval fusion as `graph` signals in `apps/backend/src/nexus/retrieval/service.py`; completion: graph/vector duplicate chunks merge and common reranking/citation rules apply.
- [X] T105 [US2] Implement graph contribution deletion and orphan cleanup workflow in `apps/backend/src/nexus/graph/deletion.py`; completion: reprocessing/deletion is idempotent and keeps supported facts from other publications.
- [X] T106 [US2] Implement retrieval/graph diagnostic endpoint and safe profile contract in `apps/backend/src/nexus/api/v1/retrieval.py`; completion: Qdrant and graph strategy counts/timing are visible without source/HyDE bodies.
- [X] T107 [US2] Add retrieval evaluation runner for dense, sparse, hybrid, HyDE, expansion, graph, and BGE profiles in `apps/backend/src/nexus/evaluation/retrieval.py`; completion: recall, source diversity, latency, token, and cost deltas are recorded.
- [X] T108 [US2] Validate US2 unit, Qdrant, graph, security, and quality regressions in `apps/backend/tests/graph/test_graph_retrieval.py`; completion: T072-T079 pass and hybrid/graph quality targets are measurable.

**Checkpoint**: Hybrid and graph retrieval are independently testable using US1 published corpus.

---

## Phase 5: User Story 3 - Use a self-corrective grounded agent (Priority: P1)

**Goal**: Orchestrate fixed LangGraph nodes with bounded correction, typed state, grounding,
citation validation, and safe abstention.

**Independent Test**: Run answerable, weak, unanswerable, invalid-citation, provider-failure,
and forged-owner fixtures; verify fixed routing, at most two retrieval retries, at most one
answer retry, valid citations, and insufficient evidence.

### Tests

- [X] T109 [P] [US3] Create LangGraph route/topology tests for every conditional edge in `apps/backend/tests/agent/test_routing.py`; completion: HyDE/graph skip, retry, answer, abstain, and degraded paths all terminate at final response.
- [X] T110 [P] [US3] Create retry/no-op rewrite/recursion-limit tests in `apps/backend/tests/agent/test_retry_limits.py`; completion: initial plus two refinements and one answer retry are the maximum.
- [X] T111 [P] [US3] Create claim grounding tests in `apps/backend/tests/agent/test_groundedness.py`; completion: supported/unsupported/partial claims and abstention behavior are explicit.
- [X] T112 [P] [US3] Create citation resolution and stale/deleted/forged source tests in `apps/backend/tests/agent/test_citations.py`; completion: only active selected source chunks pass.
- [X] T113 [P] [US3] Create agent owner-isolation and provider-failure tests in `apps/backend/tests/security/test_agent_isolation.py`; completion: memory/retrieval/graph evidence cannot cross owner and optional failures degrade safely.

### State, nodes, and routing

- [X] T114 [P] [US3] Implement immutable AgentState identity and requested fields in `apps/backend/src/nexus/agent/state.py` citing `data-model.md` `AgentState.run_id`, `AgentState.user_id`, `AgentState.workspace_id`, `AgentState.conversation_id`, `AgentState.original_question`, `AgentState.active_query`, `AgentState.rewritten_queries`, `AgentState.query_type`, `AgentState.retrieval_plan`, `AgentState.memory_context`, `AgentState.retrieved_documents`, `AgentState.graph_context`, `AgentState.fused_documents`, `AgentState.reranked_documents`, `AgentState.selected_context`, `AgentState.generated_answer`, `AgentState.citation_references`, `AgentState.retry_count`, `AgentState.answer_retry_count`, `AgentState.groundedness_score`, `AgentState.final_status`, `AgentState.trace`; completion: validation enforces immutability, bounded counters, and exact field types.
- [X] T115 [P] [US3] Implement typed query/relevance/grounding/citation grade schemas in `apps/backend/src/nexus/agent/schemas.py`; completion: providers return only bounded enum/score/claim structures.
- [X] T116 [US3] Implement query classifier node in `apps/backend/src/nexus/agent/nodes/query_classifier.py`; completion: query type and capability hints validate and no route names originate from provider output.
- [X] T117 [US3] Implement memory retriever node adapter in `apps/backend/src/nexus/agent/nodes/memory_retriever.py`; completion: memory is owner-scoped, bounded, and labeled non-evidence.
- [X] T118 [US3] Implement query planner node with HyDE, expansion, graph, and profile decisions in `apps/backend/src/nexus/agent/nodes/query_planner.py`; completion: every plan preserves owner filter and POC bounds.
- [X] T119 [US3] Implement query rewriter node with no-op fingerprint detection and retry increment in `apps/backend/src/nexus/agent/nodes/query_rewriter.py`; completion: it cannot run or reset when `retry_count` is 2.
- [X] T120 [US3] Implement HyDE generator node as signal-only state in `apps/backend/src/nexus/agent/nodes/hyde_generator.py`; completion: output is excluded from checkpoint, evidence, and citation serializers.
- [X] T121 [US3] Implement hybrid retrieval node adapter in `apps/backend/src/nexus/agent/nodes/hybrid_retriever.py`; completion: original/active queries and trace produce only retrieval candidates.
- [X] T122 [US3] Implement optional graph retrieval node adapter in `apps/backend/src/nexus/agent/nodes/graph_retriever.py`; completion: only source-resolved graph candidates enter state.
- [X] T123 [US3] Implement fusion and dedup node in `apps/backend/src/nexus/agent/nodes/result_fusion.py`; completion: all candidate signals share stable chunk identity and RRF.
- [X] T124 [US3] Implement parent expansion node in `apps/backend/src/nexus/agent/nodes/parent_expander.py`; completion: active owner/publication parent context remains bounded.
- [X] T125 [US3] Implement reranker node in `apps/backend/src/nexus/agent/nodes/reranker.py`; completion: BGE provider output is validated and timeout falls back to fused order.
- [X] T126 [US3] Implement document relevance grader in `apps/backend/src/nexus/agent/nodes/document_grader.py`; completion: output deterministically selects answer, rewrite, or insufficient evidence.
- [X] T127 [US3] Implement answer generator with structured claims and proposed source IDs in `apps/backend/src/nexus/agent/nodes/answer_generator.py`; completion: only selected evidence and separately labeled memory are inputs.
- [X] T128 [US3] Implement claim-level groundedness grader in `apps/backend/src/nexus/agent/nodes/groundedness_grader.py`; completion: every unsupported claim is identified and cannot pass as grounded.
- [X] T129 [US3] Implement citation validator with active publication/owner/source/claim checks in `apps/backend/src/nexus/agent/nodes/citation_validator.py`; completion: HyDE, memory, graph text, stale, and nonexistent citations fail.
- [X] T130 [US3] Implement typed terminal response construction and final permission revalidation in `apps/backend/src/nexus/agent/nodes/final_response.py`; completion: only answered, insufficient, cancelled, or failed-safe responses serialize.
- [X] T131 [US3] Implement fixed conditional router functions and recursion/step limits in `apps/backend/src/nexus/agent/routing.py`; completion: routes use only validated decisions and no more than two retrieval refinements/one answer retry.
- [X] T132 [US3] Assemble LangGraph topology and dependency injection in `apps/backend/src/nexus/agent/graph.py`; completion: all 15 required nodes are reachable exactly through the approved edges.
- [X] T133 [US3] Implement safe node trace recorder and evaluation-compatible run summary in `apps/backend/src/nexus/agent/traces.py`; completion: every node/edge records timing, decisions, counts, usage, and provenance without sensitive bodies.
- [X] T134 [US3] Implement idempotent agent run service and bounded LangGraph checkpoint integration in `apps/backend/src/nexus/agent/service.py`; completion: duplicate run keys do not create duplicate user-visible answers.
- [X] T135 [US3] Implement agent run/start/status/trace endpoints with optional typed progress in `apps/backend/src/nexus/api/v1/agent.py`; completion: API contract and safe error/degraded states are enforced.
- [X] T136 [US3] Add agent evaluation metrics for route, retry, groundedness, citations, insufficient evidence, latency, tokens, and cost in `apps/backend/src/nexus/evaluation/agent.py`; completion: metrics can compare workflow versions.
- [X] T137 [US3] Validate US3 route, retry, grounding, citation, isolation, and regression suites in `apps/backend/tests/agent/test_routing.py`; completion: T109-T113 pass and all loop/unsupported-claim fixtures terminate safely.

**Checkpoint**: The self-corrective graph is independently testable against mocked/real retrieval.

---

## Phase 6: User Story 4 - Use governed personal memory (Priority: P2)

**Goal**: Provide bounded short-term checkpoints and consented, reviewable, expiring,
owner-isolated structured/semantic memory separated from evidence.

**Independent Test**: Resume a conversation, promote an allowed preference, retrieve it, reject
ordinary/sensitive/document text, correct it, revoke consent, expire it, and delete all
representations with no cross-owner access.

### Tests

- [X] T138 [P] [US4] Create user/owner/tenant memory isolation tests for PostgreSQL, checkpoint, and Qdrant paths in `apps/backend/tests/security/test_memory_isolation.py`; completion: every cross-owner read/write/delete/query case is denied.
- [X] T139 [P] [US4] Create unintended-write and promotion-policy tests in `apps/backend/tests/memory/test_promotion.py`; completion: ordinary, sensitive, credential, transient, and document facts do not promote.
- [X] T140 [P] [US4] Create memory relevance and PostgreSQL revalidation tests in `apps/backend/tests/integration/test_memory_retrieval.py`; completion: stale/expired/revoked Qdrant results are dropped.
- [X] T141 [P] [US4] Create retention, correction, consent revocation, and deletion completeness tests in `apps/backend/tests/memory/test_memory_lifecycle.py`; completion: every representation/layer is tracked and retrievability stops first.
- [X] T142 [P] [US4] Create conversation checkpoint/resume and summary tests in `apps/backend/tests/agent/test_checkpoint_memory.py`; completion: bounded state resumes and raw history is not copied to long-term memory.

### Implementation

- [X] T143 [P] [US4] Implement MemoryPolicy and Consent records in `apps/backend/src/nexus/memory/models.py` citing `data-model.md` `MemoryPolicy.id`, `MemoryPolicy.owner_id`, `MemoryPolicy.allowed_categories`, `MemoryPolicy.consent_required`, `MemoryPolicy.retention_days`, `MemoryPolicy.max_memories`, `MemoryPolicy.version`, `Consent.state`, `Consent.version`, `Consent.categories`, `Consent.granted_at`, `Consent.revoked_at`; completion: policy/consent version and category rules are enforced.
- [X] T144 [P] [US4] Implement StructuredMemory records in `apps/backend/src/nexus/memory/models.py` citing `data-model.md` `StructuredMemory.id`, `StructuredMemory.owner_id`, `StructuredMemory.workspace_id`, `StructuredMemory.category`, `StructuredMemory.content`, `StructuredMemory.source_type`, `StructuredMemory.source_reference`, `StructuredMemory.source_range`, `StructuredMemory.status`, `StructuredMemory.version`, `StructuredMemory.consent_version`, `StructuredMemory.policy_version`, `StructuredMemory.created_at`, `StructuredMemory.updated_at`, `StructuredMemory.expires_at`; completion: all cited version/scope/status/time rules are enforced.
- [X] T145 [P] [US4] Implement ConversationSummary and CheckpointRecord metadata in `apps/backend/src/nexus/memory/models.py` citing `data-model.md` `ConversationSummary.id`, `ConversationSummary.owner_id`, `ConversationSummary.conversation_id`, `ConversationSummary.source_range`, `ConversationSummary.content_hash`, `ConversationSummary.summary_version`, `CheckpointRecord.owner_id`, `CheckpointRecord.conversation_id`, `CheckpointRecord.checkpoint_id`, `CheckpointRecord.parent_id`, `CheckpointRecord.expires_at`; completion: bounded source/version/expiry constraints are enforced.
- [X] T146 [P] [US4] Implement SemanticMemory payload and outbox models in `apps/backend/src/nexus/memory/models.py` citing `data-model.md` `SemanticMemory.memory_id`, `SemanticMemory.memory_version`, `SemanticMemory.owner_id`, `SemanticMemory.workspace_id`, `SemanticMemory.active`, `SemanticMemory.consent_version`, `SemanticMemory.policy_version`, `SemanticMemory.expires_at`, `SemanticMemory.content_hash`; completion: point identity and owner filter fields are mandatory.
- [X] T147 [US4] Add memory/consent/policy/summary/checkpoint/outbox/deletion tables and indexes in `apps/backend/migrations/versions/0003_nrag1_memory.py`; completion: migration is reversible and unique/owner/version/index rules match the cited model.
- [X] T148 [US4] Implement LangGraph checkpointer/Store adapter with owner/conversation namespace and compatible-version fallback in `apps/backend/src/nexus/memory/checkpoint.py`; completion: save/load/delete/expire operate only on trusted bounded state.
- [X] T149 [US4] Implement bounded summary generation and refresh in `apps/backend/src/nexus/memory/summaries.py`; completion: source range/hash/version is recorded and raw history is not unbounded.
- [X] T150 [US4] Implement stable-preference/project-context candidate evaluation and promotion policy in `apps/backend/src/nexus/memory/promotion.py`; completion: consent/category/sensitivity/stability/source rules produce explicit promote/conversation-only/reject/review decisions.
- [X] T151 [US4] Implement authoritative structured-memory repository and transactional outbox in `apps/backend/src/nexus/memory/repositories.py`; completion: create/correct/supersede/revoke/expire all require owner scope and optimistic version.
- [X] T152 [US4] Implement dedicated Qdrant semantic-memory adapter and mandatory owner/active/consent/policy/expiry filter in `apps/backend/src/nexus/memory/semantic.py`; completion: no document collection is touched and stale points are invalidated.
- [X] T153 [US4] Implement memory search, relevance threshold, deduplication, and PostgreSQL revalidation in `apps/backend/src/nexus/memory/retrieval.py`; completion: results are bounded, current, owner-scoped, and separate from evidence.
- [X] T154 [US4] Implement `MemoryContext(non_evidence=true)` RAG adapter in `apps/backend/src/nexus/memory/rag_adapter.py`; completion: agent receives bounded memory but citation/evidence serializers reject it.
- [X] T155 [US4] Implement memory review/correction/consent revocation services in `apps/backend/src/nexus/memory/services.py`; completion: corrections version old records and revocation disables new writes/retrieval immediately.
- [X] T156 [US4] Implement retention/expiration worker and idempotent deletion across Qdrant, PostgreSQL, checkpoint, summary, cache, and outbox in `apps/backend/src/nexus/memory/lifecycle.py`; completion: visibility stops first and completion requires every registered layer.
- [X] T157 [US4] Implement memory list/create/update/consent/delete endpoints in `apps/backend/src/nexus/api/v1/memory.py`; completion: API contracts, safe review fields, and workflow status match the design.
- [X] T158 [US4] Integrate memory policy/consent context into the agent memory node in `apps/backend/src/nexus/agent/nodes/memory_retriever.py`; completion: every run revalidates current consent/policy before use.
- [X] T159 [US4] Validate US4 checkpoint, policy, retrieval, isolation, retention, deletion, and agent-separation suites in `apps/backend/tests/memory/test_memory_lifecycle.py`; completion: T138-T142 pass and no memory appears in document evidence/citations.

**Checkpoint**: Governed memory is independently testable and safely integrated with the agent.

---

## Phase 7: User Story 5 - Operate NRAG1 through a complete frontend (Priority: P2)

**Goal**: Deliver the typed, accessible, authentication-aware Next.js demo for ingestion,
chat, citations, traces, deletion, and memory.

**Independent Test**: From a clean browser, sign in, upload, observe jobs, ask a question, inspect
citations/traces, handle insufficient evidence, review/delete memory, and verify protected routes.

### Tests

- [X] T160 [P] [US5] Create API-client/error/credentialed-request/CSRF frontend tests in `apps/frontend/tests/api-client.test.ts`; completion: all envelope and safe error states are covered.
- [X] T161 [P] [US5] Create auth middleware, protected layout, and session-expiry tests in `apps/frontend/tests/auth-routing.test.ts`; completion: no protected content renders before server validation.
- [X] T162 [P] [US5] Create upload/job/delete/retry/reprocess component tests in `apps/frontend/tests/documents.test.tsx`; completion: all ingestion states and safe errors are accessible.
- [X] T163 [P] [US5] Create chat/citation/trace/insufficient-evidence component tests in `apps/frontend/tests/chat.test.tsx`; completion: citations resolve from typed response and generated-only text is absent.
- [X] T164 [P] [US5] Create memory review/correct/revoke/delete tests in `apps/frontend/tests/memory.test.tsx`; completion: status and workflow completion reflect backend truth.
- [X] T165 [P] [US5] Create full POC e2e journey in `apps/frontend/tests/e2e/nrag1.spec.ts`; completion: login-upload-ready-chat-citation-trace-memory-delete flow succeeds under local fixtures.

### Frontend implementation

- [X] T166 [P] [US5] Generate/check frontend source, job, retrieval, agent, citation, trace, and memory types from OpenAPI in `apps/frontend/lib/contracts/generated.ts`; completion: strict typecheck covers all contracts.
- [X] T167 [P] [US5] Implement session state, login/logout actions, and anonymous transition handling in `apps/frontend/lib/auth/`; completion: no tokens/password hashes are stored in browser state.
- [X] T168 [US5] Implement public sign-in route and accessible form in `apps/frontend/app/(public)/sign-in/page.tsx`; completion: keyboard validation and safe credential errors work.
- [X] T169 [US5] Implement route middleware and protected server layout with session validation in `apps/frontend/middleware.ts` and `apps/frontend/app/(protected)/layout.tsx`; completion: protected data never renders before trusted session validation.
- [X] T170 [P] [US5] Implement accessible base shadcn/ui primitives, focus/skip-link styles, and toasts in `apps/frontend/components/ui/` and `apps/frontend/app/globals.css`; completion: required controls and loading/empty/error states are keyboard accessible.
- [X] T171 [US5] Implement document list, upload, validation, progress, retry/reprocess, and delete UI in `apps/frontend/app/(protected)/documents/`; completion: frontend follows source/job/deletion contracts and never renders partial source as ready.
- [X] T172 [US5] Implement document/job detail with stage timeline and source metadata in `apps/frontend/app/(protected)/documents/[id]/page.tsx`; completion: safe stage/provider/error/provenance fields are visible.
- [X] T173 [US5] Implement chat route, typed streaming events, and conversation controls in `apps/frontend/app/(protected)/chat/`; completion: answered/degraded/insufficient-evidence states render without exposing raw trace content.
- [X] T174 [US5] Implement citation drawer with source type and page/slide/sheet/bbox/timestamp in `apps/frontend/components/citations/citation-drawer.tsx`; completion: citations use only real chunk fields and open the correct location.
- [X] T175 [US5] Implement retrieval/agent trace summary components in `apps/frontend/components/traces/`; completion: strategy counts, HyDE/graph use, rerank, retry, grounding, timing, and usage are visible without sensitive bodies.
- [X] T176 [US5] Implement memory review, correction, consent/revocation, expiry, and deletion UI in `apps/frontend/app/(protected)/memory/page.tsx`; completion: completion state follows backend workflow and memory is visibly separate from documents.
- [X] T177 [US5] Implement agent run detail/status polling route in `apps/frontend/app/(protected)/runs/[id]/page.tsx`; completion: running, answered, insufficient, cancelled, and failed-safe states serialize safely.
- [X] T178 [US5] Implement reusable API state hooks for upload, jobs, chat, trace, deletion, and memory in `apps/frontend/lib/api/hooks.ts`; completion: retry, stale-response, and cancellation behavior are consistent.
- [X] T179 [US5] Validate frontend component, route, and e2e suites in `apps/frontend/tests/e2e/nrag1.spec.ts`; completion: T160-T165 pass and protected/insufficient/citation/memory states are visible.

**Checkpoint**: The complete NRAG1 demo is operable through the frontend.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Complete local operations, evaluation, docs, security regression, and whole-demo validation.

- [X] T180 [P] Add PostgreSQL, Redis, MinIO, Qdrant, and Neo4j readiness/startup checks and safe 200/503 schemas in `apps/backend/src/nexus/platform/health.py`; completion: bounded dependency checks expose no connection details.
- [X] T181 [P] Add repeatable Qdrant document/memory collection/index setup and Neo4j constraint/template setup in `apps/backend/src/nexus/platform/initialize_stores.py`; completion: the command is idempotent and uses versioned payload/constraint manifests.
- [X] T182 [P] Add POC evaluation dataset manifest covering modalities, exact/paraphrase/multi-hop, HyDE benefit, graph support, memory, retries, citations, and isolation in `apps/backend/tests/evaluation/dataset.json`; completion: every required demonstration category has versioned cases.
- [X] T183 [P] Add evaluation runner and aggregate quality/security/latency/token/cost metrics in `apps/backend/src/nexus/evaluation/runner.py` citing `data-model.md` `EvaluationRun.id`, `EvaluationRun.dataset_version`, `EvaluationRun.configuration_version`, `EvaluationRun.workflow_version`, `EvaluationRun.quality_metrics`, `EvaluationRun.security_metrics`, `EvaluationRun.latency_metrics`, `EvaluationRun.token_metrics`, `EvaluationRun.cost_metrics`, and `EvaluationRun.completed_at`; completion: report versions and baseline/config comparisons are reproducible.
- [X] T184 [P] Add complete upload/reprocess/deletion failure-injection suite in `apps/backend/tests/integration/test_deletion_completeness.py` citing `data-model.md` `DeletionWorkflow.id`, `DeletionWorkflow.owner_id`, `DeletionWorkflow.scope_type`, `DeletionWorkflow.visibility_layer`, `DeletionWorkflow.qdrant_layer`, `DeletionWorkflow.neo4j_layer`, `DeletionWorkflow.postgres_layer`, `DeletionWorkflow.object_storage_layer`, `DeletionWorkflow.checkpoint_cache_layer`, `DeletionWorkflow.status`, and `DeletionWorkflow.completed_at`; completion: every registered derived-data layer can fail/retry and reports completion correctly.
- [X] T185 [P] Add full owner-isolation matrix across session, documents, jobs, chunks, Qdrant, Neo4j, memory, runs, traces, and deletion in `apps/backend/tests/security/test_owner_isolation.py`; completion: every tested boundary is release-blocking.
- [X] T186 [P] Add dangerous input/capability tests for arbitrary code, SQL, Cypher, shell, path, upload, and provider prompt injection in `apps/backend/tests/security/test_unsafe_input.py`; completion: no model/user field can execute or construct a restricted operation.
- [X] T187 [P] Add POC performance/load fixtures for small corpus, 8-12 passage retrieval, and agent 8-second target in `apps/backend/tests/performance/test_poc_budgets.py`; completion: latency, token, cost, and source-count measurements are reported.
- [X] T188 [P] Document local startup, migration, initialize-stores, worker, frontend, tests, health, shutdown, reset, and provider selection in `docs/local-development.md`; completion: a clean developer reaches the authenticated home in 30 minutes.
- [X] T189 [P] Document architecture/provider boundaries, publication, permission filter, graph safety, agent retry, and memory separation decisions in `docs/architecture/`; completion: every cross-system invariant and POC tradeoff is stated.
- [X] T190 [P] Add safe POC limits and experimental-default rationale to `docs/evaluation/poc-defaults.md`; completion: all plan defaults are configurable, versioned, and not presented as production constants.
- [X] T191 Run backend lint, type, unit, integration, API, security, modality, graph, agent, deletion, evaluation, and migration checks from `apps/backend/pyproject.toml`; completion: every required check passes and no security gate is suppressed.
- [X] T192 Run frontend lint, typecheck, component, and e2e checks from `apps/frontend/package.json`; completion: all checks pass without unauthorized/protected-state regressions.
- [X] T193 Execute every scenario in `specs/007-nrag1-poc/quickstart.md`; completion: configure/start/migrate/ingest/retrieve/agent/memory/isolation/delete/reset all match expected outcomes.
- [X] T194 Review the completed implementation against the constitution and Feature 007 spec in `specs/007-nrag1-poc/checklists/implementation.md`; completion: security, owner isolation, publication, graph provenance, grounding, citations, memory, deletion, and POC scope have explicit evidence and no unresolved violation.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (T001-T010)**: no dependencies and can begin immediately.
- **Foundational (T011-T035)**: depends on setup; blocks every story.
- **US1 (T036-T071)**: depends on foundation and establishes published chunks/sources.
- **US2 (T072-T108)**: depends on US1 published source, chunk, and Qdrant contracts.
- **US3 (T109-T137)**: can be unit-tested against fake providers after foundation, but full integration depends on US2 retrieval/graph and US4 memory adapter.
- **US4 (T138-T159)**: can implement after foundation; end-to-end agent integration depends on US3 memory-retriever adapter.
- **US5 (T160-T179)**: can build UI against contracts after foundation; end-to-end validation depends on each corresponding backend story.
- **Polish (T180-T194)**: depends on all desired story increments.

### User Story Dependency Graph

```text
Foundation
  ├── US1 Ingestion ──> US2 Retrieval/Graph
  │                       └──> US3 Agent
  ├── US4 Memory ─────────────> US3 Agent
  └── Contracts ──────────────> US5 Frontend
US3 + US4 -> Full chat/memory frontend
All stories -> Evaluation, deletion, docs, release gates
```

### Parallel Opportunities

- Setup package initialization, Compose, environment, gitignore, and fixture docs are parallel after T001.
- Foundational base models, responses, Redis, audit, observability, clients, protocols, and frontend contracts are parallel after configuration.
- US1 parser/provider adapters T053-T057, modality tests, and model/schema files are parallel.
- US2 dense, sparse, planner, HyDE, expansion, and graph schema tasks are parallel after shared filter/retrieval contracts.
- US3 node files are parallel when they depend only on typed state and provider contracts; graph assembly follows nodes.
- US4 model, policy, checkpoint, and Qdrant schema tasks are parallel; synchronization/lifecycle follows.
- US5 typed client, primitives, and page components can proceed in parallel after OpenAPI/types stabilize.

## Parallel Example: US1

```text
Task: T036 "Upload validation/security fixtures"
Task: T037 "Modality fixtures"
Task: T038 "State/idempotency tests"
Task: T039 "Publication rollback tests"
Task: T040 "Deletion-layer tests"

Task: T053 "Docling adapter"
Task: T054 "PaddleOCR adapter"
Task: T055 "Whisper-compatible adapter"
Task: T056 "VLM adapter"
Task: T057 "Embedding adapter"
```

## Parallel Example: US2

```text
Task: T083 "Dense Qdrant search"
Task: T084 "Sparse search"
Task: T085 "Query planner"
Task: T086 "HyDE adapter"
Task: T087 "Query expansion"

Task: T094 "Graph schemas"
Task: T097 "Graph extraction"
Task: T099 "Neo4j bootstrap/adapter boundary"
Task: T100 "Cypher template registry"
```

## Parallel Example: US3

```text
Task: T116-T125 "Independent LangGraph nodes"
Task: T126-T130 "Grade, generation, citation, terminal nodes"
Task: T109-T113 "Routing/retry/grounding/citation/isolation tests"
```

## Implementation Strategy

### MVP First

1. Complete Setup and Foundational.
2. Complete US1 through text/PDF + one provider path, atomic publication, and deletion.
3. Add only required frontend upload/job views needed to exercise US1.
4. **Stop and validate**: one source can be uploaded, published, and deleted with no cross-owner leakage.
5. Add US2 for dense/sparse/RRF/HyDE and a small graph fixture.
6. Add US3 for grounded chat and abstention.
7. Add US4 memory and US5 full demo UI.

### Incremental Delivery

1. Foundation + US1: ingestion MVP.
2. US2: hybrid retrieval, graph evidence, reranking.
3. US3: visible self-corrective grounded agent.
4. US4: governed memory.
5. US5: complete typed Next.js POC.
6. Polish: evaluation, deletion, security, operations, and documentation.

### Simplest Safe Implementation Rules

- Use one backend process, one worker queue/profile, one owner scope, and one active workspace.
- Prefer adapters, mocks, and provider configuration over custom model infrastructure.
- Use file/point/contribution deletion workflows rather than production HA or multi-region
  replicas.
- Keep all POC limits centralized and experimental.
- Do not add enterprise tenant administration, Kubernetes, autoscaling, enterprise SSO,
  production HA, or unrelated retrieval algorithms.

## Notes

- Every checklist task is one line, has a sequential ID, exact path, and explicit completion
  criterion.
- [P] marks different files with no incomplete prerequisite.
- [US1]-[US5] trace directly to the five specification stories.
- Tests are written and observed failing before corresponding implementation.
