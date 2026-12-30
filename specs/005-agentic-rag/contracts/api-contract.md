# API Contract: Self-Corrective Agentic RAG

## POST `/api/v1/agent/runs`

Authenticated, tenant-scoped request:

```json
{
  "conversation_id": "uuid",
  "question": "user question",
  "profile": "grounded-default",
  "idempotency_key": "opaque-key",
  "stream": true
}
```

Tenant and user are derived from the trusted session. The request cannot supply ACL,
permissions, document IDs for forced access, graph/Cypher text, route names, or retry counters.

Response begins with a run ID and may stream typed progress events:

```json
{
  "run_id": "uuid",
  "status": "running",
  "workflow_version": "version"
}
```

Progress events are safe node/status messages, not raw prompts, memory, evidence, HyDE, or
provider responses.

## Completed answer

```json
{
  "run_id": "uuid",
  "status": "answered",
  "answer": "grounded answer",
  "citations": [
    {
      "citation_key": "c1",
      "chunk_id": "stable-chunk-id",
      "document_id": "uuid",
      "source_id": "uuid",
      "publication_id": "uuid",
      "source_ref": "document/page-or-location",
      "claim_ids": ["claim-1"]
    }
  ],
  "meta": {
    "retry_count": 1,
    "configuration_version": "version",
    "trace_id": "opaque-trace"
  }
}
```

## Insufficient evidence

```json
{
  "run_id": "uuid",
  "status": "insufficient_evidence",
  "answer": "The available authorized sources do not support a reliable answer.",
  "citations": [],
  "meta": {
    "retry_count": 2,
    "reason_code": "evidence_exhausted"
  }
}
```

No confident unsupported factual answer is included.

## GET `/api/v1/agent/runs/{run_id}`

Returns current terminal/run status for the current tenant/user. Streaming trace access is
separate from answer delivery and requires trace permission.

## GET `/api/v1/agent/runs/{run_id}/trace`

Authorized safe trace only:

- Node and transition sequence
- Durations and provider/model versions
- Rewrite/retry counts
- HyDE/graph usage state
- Retrieval candidate counts/provenance references
- Groundedness and citation validation status
- Token/cost estimates
- Safe error and degraded mode

It excludes raw question, memory, HyDE, rewrites, source content, answer drafts, and provider
exception bodies.

## Status handling

- 202: accepted run
- 200: completed/queried run
- 400/422: invalid question, conversation, profile, or bound
- 401/403: unauthenticated/unauthorized run, conversation, or trace
- 404: undisclosed run/conversation
- 409: idempotency key conflict
- 429: budget/rate limit
- 503: required base capability unavailable

Optional graph, HyDE, expansion, or reranker degradation may continue only when the resulting
evidence remains sufficient and the diagnostic is marked.
