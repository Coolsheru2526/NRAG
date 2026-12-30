# Implementation Plan: Multimodal Document Ingestion

**Branch**: `002-multimodal-ingestion` | **Date**: 2026-12-28 | **Spec**: [spec.md](./spec.md)

## Summary

Implement an asynchronous, tenant-isolated multimodal ingestion pipeline. Authenticated uploads
are validated and stored in MinIO/S3-compatible object storage, then processed by Celery
workers using Redis. Docling supplies layout-aware document parsing; PaddleOCR is the default
OCR engine/fallback; Whisper-compatible transcription and a configurable vision-language model
enrich audio/video and visual material. PostgreSQL stores durable metadata, while Qdrant holds
child-chunk embeddings and permission-bearing payloads.

The pipeline is explicit and resumable: upload, validation, object storage, job creation,
parsing, OCR/transcription/visual extraction, normalization, semantic chunking, parent-child
construction, embedding, indexing, and publication. Provider ports keep OCR, VLM,
transcription, and embedding implementations replaceable. Search visibility is controlled by a
single published-version record, so partial or failed runs remain private.

## Technical Context

**Language/Version**: Python 3.12+

**Primary Dependencies**: FastAPI, Pydantic 2.x, SQLAlchemy 2.x, Alembic, Celery, Redis client,
Docling, PaddleOCR adapter, configurable Whisper-compatible adapter, configurable VLM adapter,
configurable embedding adapter, MinIO/S3-compatible client, Qdrant client

**Storage**: PostgreSQL for document/job/chunk/publication metadata; MinIO/S3-compatible object
storage for originals and non-durable processing artifacts; Redis for Celery broker/result and
idempotency locks; Qdrant for staged/published embeddings and retrieval payloads

**Testing**: pytest; Celery eager/integration modes; PostgreSQL, Redis, MinIO, and Qdrant test
containers; deterministic parser/provider fixtures and contract tests

**Target Platform**: Container-friendly Linux workers and web service; local Windows, macOS, or
Linux development through Docker Compose dependencies

**Project Type**: Modular backend feature with asynchronous workers and versioned HTTP contracts

**Performance Goals**: Upload acknowledgement within 10 seconds excluding client transfer for
normal files; bounded workers per modality; resumable stage retries; stable page/slide/sheet
and timestamp provenance

**Constraints**: Tenant and permission metadata survives every stage; no partial publication;
no provider is hardcoded; no arbitrary model-generated code or query execution; secrets stay
in configuration providers; deletion must cover source, chunks, vectors, and derived artifacts

**Scale/Scope**: Batch enterprise ingestion for the named document, image, audio, and video
families; excludes retrieval ranking, graph extraction, agents, and answer generation

## Constitution Check

*GATE: Passed before Phase 0; re-evaluated after Phase 1.*

| Constitution requirement | Compliance |
|---|---|
| Modular architecture | API, upload validation, storage, orchestration, parsers, enrichment, normalization, chunking, embedding, indexing, publication, and deletion are separate modules behind explicit protocols. |
| Enterprise security | Every service/repository operation requires trusted tenant context and permission checks. Inputs are validated before storage. Secrets are configuration-only, Qdrant payloads carry authorization scope, and sensitive operations are audited. |
| Reliable multimodal ingestion | A canonical schema preserves source, structure, page, slide, sheet, bounding-box, and timestamp provenance. Runs are idempotent, observable, and atomically published. |
| Retrieval quality | Child chunks are independently indexed with parent and source references; partial indexes are never published. |
| Knowledge graph integrity | No graph extraction is added. Normalized units carry evidence/provenance for a later graph feature. |
| Agent reliability | No agent workflow or model-generated query execution is introduced. |
| Testing | Modality fixtures and failure-boundary tests cover parsing, OCR, visual, transcription, embedding, indexing, retry, rollback, and deletion. Tenant isolation and incomplete publication are release gates. |
| Observability | Stage status, attempt, latency, processor/model identity, counts, and safe error codes are recorded without source content or secrets. |
| Maintainability | Python type hints, Pydantic canonical schemas, provider ports, migrations, centralized configuration, and reproducible local setup are required. |
| Frontend quality | Progress and citations consume typed tenant-scoped job/document contracts; no unauthorized source or chunk is exposed. |
| Delivery discipline | Scope excludes retrieval ranking, graph, agent, and answer generation while preserving explicit extension points. |

No constitution violations require justification.

## Project Structure

### Documentation (this feature)

```text
specs/002-multimodal-ingestion/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── contracts/
    ├── api-contract.md
    └── ingestion-contracts.md
```

### Source Code (repository root)

```text
apps/backend/src/nexus/
├── ingestion/
│   ├── api/
│   ├── config.py
│   ├── schemas/
│   │   ├── canonical.py
│   │   ├── chunks.py
│   │   └── jobs.py
│   ├── domain/
│   │   ├── states.py
│   │   ├── transitions.py
│   │   ├── chunking.py
│   │   └── publication.py
│   ├── ports/
│   │   ├── parsers.py
│   │   ├── ocr.py
│   │   ├── vision.py
│   │   ├── transcription.py
│   │   ├── embedding.py
│   │   ├── object_store.py
│   │   └── vector_index.py
│   ├── adapters/
│   │   ├── docling/
│   │   ├── paddleocr/
│   │   ├── whisper_compatible/
│   │   ├── vision/
│   │   ├── embeddings/
│   │   ├── minio_s3.py
│   │   └── qdrant.py
│   ├── repositories/
│   ├── services/
│   └── workers/
│       ├── celery_app.py
│       ├── ingestion_tasks.py
│       └── deletion_tasks.py
├── database/migrations/
└── tests/
    ├── ingestion/
    │   ├── unit/
    │   ├── contract/
    │   ├── integration/
    │   ├── modalities/
    │   └── security/
    └── fixtures/ingestion/
```

**Structure Decision**: The ingestion feature remains within the modular backend foundation.
Provider-specific adapters are isolated from domain orchestration, enabling test doubles and
configuration swaps. Celery workers use the same service/repository authorization and tenant
context modules as interactive requests.

## Pipeline Design

```text
upload
  -> validate (authorization, filename, MIME, magic bytes, limits, safety)
  -> store original
  -> create document/job/version records
  -> dispatch parse
  -> Docling or modality adapter parse
  -> OCR / transcription / visual enrichment
  -> canonical normalization
  -> structure-aware semantic chunking
  -> parent-child construction
  -> embedding
  -> Qdrant staging index
  -> completeness validation
  -> PostgreSQL publication-pointer commit
  -> old staging cleanup
```

Each stage writes an idempotent stage result keyed by tenant, job, stage name, input digest,
and provider configuration fingerprint. A stage may be skipped only when its persisted
result is complete for the same immutable inputs. Worker tasks carry only identifiers, tenant
scope, and attempt information; they never trust browser-supplied storage URLs or tenant IDs.

## Provider Configuration

Central configuration selects providers and versions:

- OCR: `paddleocr` default; fallback/alternate provider implementations implement `OcrEngine`.
- VLM: provider name, model identifier, endpoint/credentials reference, timeout, and budget.
- Transcription: `whisper-compatible` provider name/model/endpoint configuration.
- Embedding: provider name/model/dimensions/batch size; dimensions must be compatible with the
  selected Qdrant collection schema.
- Parsing: Docling default for supported documents; modality adapters for CSV/HTML/images/audio/video.

Pipeline version fingerprints include provider identity, model revision, prompt/template
revision, parser version, chunking configuration, and embedding dimensions. Secrets are named
configuration references, not pipeline metadata.

## Job State and Retry Strategy

Primary states are `queued`, `validating`, `validated`, `storing`, `parsing`, `enriching`,
`normalizing`, `chunking`, `embedding`, `indexing`, `publishing`, `completed`, `failed`,
`cancelled`, and `deleting`. Terminal deletion completion is tracked separately.

Retries resume from the first incomplete stage. A Redis lease prevents concurrent execution;
PostgreSQL version checks resolve races. Celery retry applies only to transient provider,
network, or dependency failures with bounded exponential backoff and jitter. Deterministic
validation, malformed source, and permanent authorization failures move directly to `failed`
or cancellation without blind retries.

Upload and reprocess idempotency keys are unique per tenant operation. Object and stage keys
include digest and pipeline version. Qdrant point IDs are deterministic from publication,
child-chunk ID, and embedding provider fingerprint.

## Publication and Rollback

Runs index into an unpublished version namespace using a deterministic publication ID and
`published=false` payload. Retrieval contracts select only the document's current publication
ID from PostgreSQL. After all child chunks pass completeness, vector-count, metadata, and
permission checks, a database transaction switches the current publication pointer and marks
the job completed. The pointer switch is the atomic visibility boundary.

On any failure before the switch, the prior publication remains current. Rollback deletes the
failed run's Qdrant points and temporary artifacts, while retaining immutable run metadata and
safe failure diagnostics. After a successful switch, stale publication points are deleted in
an idempotent cleanup task. Cleanup failure blocks no publication but is observable/retryable.

## Reprocessing and Deletion

Reprocessing creates a new immutable pipeline/source-version run and never overwrites the
current publication. Deletion first revokes the document's publication pointer, immediately
blocking retrieval, and then schedules per-layer deletion records for Qdrant points, chunks,
normalized artifacts, source object, and derived metadata. Each layer transitions independently
and retries idempotently. Deletion is complete only after every layer reports success.

Active jobs are cancellation-requested during deletion and may resume only to finalize
cleanup. The audit record retains identities and safe status, never source content.

## Phase 0 Research

See [research.md](./research.md). It records decisions for Docling normalization, OCR and VLM
fallback boundaries, transcription, semantic chunking, stable IDs, Celery ownership, Qdrant
publication, and deletion. All planning decisions are resolved.

## Phase 1 Design

- Canonical entities and state transitions: [data-model.md](./data-model.md)
- Upload/job/publication/deletion HTTP contracts: [contracts/api-contract.md](./contracts/api-contract.md)
- Parser, enrichment, chunk, embedding, and provider schemas: [contracts/ingestion-contracts.md](./contracts/ingestion-contracts.md)
- End-to-end validation: [quickstart.md](./quickstart.md)

### Post-design Constitution Check

The design passes all applicable gates. Trusted tenant scope is mandatory at API, service,
repository, object-storage, Redis lock, Celery task, and Qdrant payload boundaries. Provider
outputs normalize into Pydantic schemas; partial results cannot publish; retries are bounded
and idempotent; model and processor provenance is recorded; and deletion covers every derived
layer. No unrelated retrieval, graph, or agent behavior is added.

## Complexity Tracking

No constitution violations or exception justifications are required.
