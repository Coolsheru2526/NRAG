# Quickstart: Multimodal Ingestion Validation

## Prerequisites

- Feature 001 backend foundation running
- Python 3.12+
- Docker Compose with PostgreSQL, Redis, MinIO, and Qdrant
- Provider configuration for OCR, optional VLM, Whisper-compatible transcription, and
  embeddings; test doubles may replace hosted providers
- No production secrets in `.env`

## 1. Start dependencies

```powershell
docker compose up -d postgres redis minio qdrant
docker compose ps
```

Expected: all dependency health checks pass and each MinIO bucket/Qdrant collection is initialized
by documented setup.

## 2. Configure and migrate

From `apps\backend`, copy safe environment placeholders and set local provider selections.

```powershell
Copy-Item .env.example .env
uv sync
uv run alembic upgrade head
```

Expected: ingestion tables, indexes, constraints, and publication/deletion metadata migrate
without affecting Feature 001 records.

## 3. Start service and workers

```powershell
uv run uvicorn nexus.main:app --reload
uv run celery -A nexus.ingestion.workers.celery_app worker --loglevel=INFO
```

Expected: the worker receives no tenant data in task arguments beyond identifiers and reloads
the trusted run context from PostgreSQL.

## 4. Validate modalities

Use the fixture manifest in `apps\backend\tests\fixtures\ingestion` to upload:

- PDF and scanned PDF
- DOCX, PPTX, XLSX, CSV, and HTML
- PNG and JPG
- Audio with known transcript/timestamps
- Video with a known audio track

Expected: each fixture has a job, canonical blocks, available location metadata, parent/child
chunks, staged embeddings, and one completed publication.

## 5. Validate failure boundaries

Inject failures independently at upload validation, MinIO transfer, Docling parse, OCR, VLM,
transcription, normalization, chunking, embedding, Qdrant staging, publication, and stale
cleanup.

Expected:

- Transient failures retry within bounds and resume completed stages.
- Permanent/content failures become safe failed states without endless retries.
- No failed or partial run is retrieval-visible.
- A failed reprocessing run leaves the previous publication active.

## 6. Validate idempotency and concurrency

1. Repeat the same upload with the same idempotency key.
2. Retry a completed stage callback twice.
3. Deliver the same Celery task twice.
4. Start two reprocess requests.

Expected: one accepted source/run per key, no duplicate stable chunks or Qdrant points, and an
optimistic concurrency conflict safely resolved.

## 7. Validate tenant isolation and publication

Create two tenants and attempt cross-tenant upload metadata, run status, chunk inspection,
retry, reprocess, and deletion by object/run identifiers.

Expected: 403/404 non-disclosure, no cross-tenant state change, Qdrant payloads retain tenant
and permission keys, and retrieval sees only the active publication ID.

## 8. Validate deletion

Delete a fully published multimodal document, then inject a failure into each deletion layer
and retry:

- Qdrant publication points
- Chunk/extracted-unit metadata
- Normalized artifacts
- Original source object
- Derived metadata

Expected: visibility is revoked before content deletion, retries remove remaining data only,
and completion requires all registered layers.

## 9. Run automated checks

```powershell
uv run pytest
uv run pytest tests\ingestion\modalities
uv run pytest tests\ingestion\security tests\ingestion\integration
uv run alembic check
uv run ruff check
```

Expected: all modality, tenant isolation, partial-publication, idempotency, rollback, and
deletion checks pass. Any such failure blocks completion.

## 10. Shutdown

```powershell
docker compose down
```

Use a documented reset command only when fixture data is intentionally disposable.
