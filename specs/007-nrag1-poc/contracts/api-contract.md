# API and Frontend Contract: NRAG1

## Common

- Base path: `/api/v1`
- Trusted opaque session cookie
- Success/error envelopes with request ID and API version
- Owner/workspace IDs derive from session
- State-changing routes require CSRF and idempotency keys

## Authentication

| Method | Path | Result |
|---|---|---|
| POST | `/auth/login` | Secure session and safe principal |
| POST | `/auth/logout` | Revoke session |
| GET | `/auth/session` | Current owner/workspace |

## Sources and jobs

| Method | Path | Result |
|---|---|---|
| POST | `/documents/upload` | Validated source + queued run |
| GET | `/documents` | Paginated owned source list |
| GET | `/documents/{id}` | Safe metadata/publication |
| GET | `/ingestion-runs/{id}` | Stage/progress/safe error |
| POST | `/ingestion-runs/{id}/retry` | Resume eligible run |
| POST | `/documents/{id}/reprocess` | New isolated pipeline run |
| POST | `/documents/{id}/delete` | Deletion workflow |

Upload request is multipart with a bounded file and idempotency key. Responses never expose raw
object credentials.

## Agent and retrieval

### POST `/agent/runs`

```json
{
  "conversation_id": "uuid",
  "question": "question",
  "profile": "poc-grounded",
  "stream": true
}
```

Progress events are typed and safe. Final answer:

```json
{
  "run_id": "uuid",
  "status": "answered",
  "answer": "grounded text",
  "citations": [{
    "citation_key": "c1",
    "chunk_id": "stable-id",
    "document_id": "uuid",
    "publication_id": "uuid",
    "source_ref": "file/page-or-time-reference",
    "location": {"page": 2},
    "claim_ids": ["claim-1"]
  }],
  "meta": {"retry_count": 1, "configuration_version": "poc-v1"}
}
```

Terminal insufficient evidence:

```json
{"status":"insufficient_evidence","answer":"The available authorized sources do not support a reliable answer.","citations":[]}
```

### GET `/agent/runs/{id}/trace`

Safe node/strategy/timing/provider/retry/provenance summary; raw query, HyDE, memory, evidence
bodies, or exception text are omitted.

## Memory

| Method | Path | Result |
|---|---|---|
| GET/PUT | `/memory/consent` | Review/change consent |
| GET/POST | `/memory` | Review/create eligible memory |
| PATCH | `/memory/{id}` | Correct/supersede |
| DELETE | `/memory/{id}` | Idempotent deletion workflow |
| DELETE | `/memory` | Delete all owner memories |

Memory is typed `memory_non_evidence` and has no document citation fields.

## Operations

`GET /health/live`; `GET /health/ready`. Readiness checks PostgreSQL, Redis, MinIO, Qdrant, and
Neo4j without exposing connection details.

## Frontend routes/states

- `/sign-in`
- `/documents`, `/documents/[id]`
- `/chat`, `/chat/[conversationId]`
- `/memory`
- `/runs/[id]`

Protected routes redirect before content. Every page implements loading, empty, error,
degraded, denied, and insufficient-evidence states. Citation UI shows source identity and page,
slide, sheet, bbox, or timestamp. Trace UI never renders raw sensitive bodies.
