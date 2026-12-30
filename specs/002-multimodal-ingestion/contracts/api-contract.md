# HTTP API Contract: Multimodal Ingestion

## Conventions

- Base path: `/api/v1`
- Authenticated session from Feature 001 is required except operational health.
- Tenant context is derived from trusted session membership.
- Upload request validation occurs before original-object persistence.
- IDs use UUID strings; timestamps use UTC ISO-8601.
- Mutation requests require idempotency keys and CSRF protection.
- All responses use the platform envelope and safe error schema.

## Upload

### POST `/documents/upload`

Request is multipart with `file`, optional safe display name, and idempotency header. The
server detects content, enforces type/extension/size/content policy, persists the original,
creates the document/source/run metadata, and dispatches processing.

Response `202`:

```json
{
  "data": {
    "document_id": "uuid",
    "source_object_id": "uuid",
    "ingestion_run_id": "uuid",
    "status": "queued",
    "pipeline_version": "fingerprint",
    "accepted_bytes": 12345
  },
  "meta": {"request_id": "trace-id", "version": "v1"}
}
```

Rejected uploads return 400/403/409/413/415/422 as appropriate, without disclosing another
tenant's object.

## Job operations

| Method | Path | Permission | Result |
|---|---|---|---|
| GET | `/ingestion-runs` | ingestion-read | Filtered/paginated tenant runs |
| GET | `/ingestion-runs/{run_id}` | ingestion-read | Safe progress, stage, pipeline, attempts, errors |
| POST | `/ingestion-runs/{run_id}/retry` | ingestion-manage | Retry eligible failed run |
| POST | `/ingestion-runs/{run_id}/cancel` | ingestion-manage | Request bounded cancellation |
| POST | `/documents/{document_id}/reprocess` | ingestion-manage | Create new immutable run |

Progress payloads expose counts, stage, timestamps, provider identities, and safe diagnostics;
they do not expose source bytes or unrestricted model output.

## Document inspection

| Method | Path | Permission | Result |
|---|---|---|---|
| GET | `/documents/{document_id}/ingestion` | document-read | Current and historical run summary |
| GET | `/documents/{document_id}/chunks` | document-read | Tenant-authorized published metadata |
| GET | `/documents/{document_id}/publication` | document-read | Current publication and version |

Chunk inspection returns content/provenance only when the caller has document permission.
Unpublished and failed-run chunks are not available.

## Deletion

### POST `/documents/{document_id}/delete`

Requires document-delete permission and an idempotency key. Response `202` names the deletion
workflow. The system first revokes publication, then reports per-layer state:

```json
{
  "data": {
    "workflow_id": "uuid",
    "status": "deleting",
    "layers": [
      {"name": "qdrant", "status": "pending"},
      {"name": "source_object", "status": "pending"}
    ]
  },
  "meta": {"request_id": "trace-id", "version": "v1"}
}
```

`GET /deletion-workflows/{workflow_id}` returns safe per-layer progress. Retry reuses the same
workflow key and only resumes incomplete layers.

## Job status schema

```json
{
  "id": "uuid",
  "document_id": "uuid",
  "source_version": "digest",
  "pipeline_version": "fingerprint",
  "status": "parsing",
  "stage": "parsing",
  "attempt": 2,
  "progress": {"completed": 4, "total": 11},
  "providers": {
    "parser": "docling:version",
    "ocr": "paddleocr:version",
    "transcription": "configured-provider:model"
  },
  "failure": null,
  "timestamps": {}
}
```

## Publication schema

```json
{
  "id": "uuid",
  "document_id": "uuid",
  "run_id": "uuid",
  "state": "published",
  "pipeline_version": "fingerprint",
  "point_count": 120,
  "published_at": "2026-12-28T00:00:00Z"
}
```

Only a completed/published record is eligible for retrieval consumers.
