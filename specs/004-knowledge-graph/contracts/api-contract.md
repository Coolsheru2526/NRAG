# API Contract: Knowledge Graph and GraphRAG

## Conventions

- Base path: `/api/v1`
- Trusted Feature 001 tenant/auth context is mandatory.
- No endpoint accepts raw Cypher, labels, relation/property expressions, or graph tenant
  override.
- All source/content responses require document permission and active publication checks.

## Graph lifecycle

| Method | Path | Permission | Result |
|---|---|---|---|
| POST | `/graph/documents/{document_id}/build` | graph-manage | Queue current-publication graph build |
| GET | `/graph/runs` | graph-read | Paginated safe graph run list |
| GET | `/graph/runs/{run_id}` | graph-read | Safe stage/count/provider/version status |
| POST | `/graph/runs/{run_id}/retry` | graph-manage | Retry eligible staged build |
| POST | `/graph/documents/{document_id}/delete` | document-delete | Queue governed graph cleanup |

Build and retry requests carry idempotency keys. Unsafe output details and raw source content
are omitted.

## Entity and resolution review

| Method | Path | Permission | Result |
|---|---|---|---|
| GET | `/graph/entities` | graph-read | Authorized canonical entities |
| GET | `/graph/entities/{entity_id}` | graph-read | Entity aliases/provenance summary |
| GET | `/graph/resolutions` | graph-review | Ambiguous or reviewable decisions |
| POST | `/graph/resolutions/{decision_id}/decide` | graph-review | Audited merge/no-merge correction |

Entity responses provide no source chunk text until normal document permission is confirmed.

## Graph-supported retrieval

The normal Feature 003 retrieval endpoint accepts graph as a configured signal:

```json
{
  "query": "question",
  "profile": "hybrid-with-graph",
  "options": {
    "graph_depth": 2,
    "max_graph_paths": 50,
    "include_graph_provenance": true
  }
}
```

Graph depth and counts are bounded and cannot exceed profile limits. The final evidence object
continues to use Feature 003's schema. Additional provenance:

```json
{
  "retrieval_signals": ["vector_dense", "graph"],
  "graph": {
    "seed_entities": ["entity-id"],
    "path_ids": ["path-id"],
    "depth": 2,
    "support_chunk_ids": ["stable-chunk-id"]
  }
}
```

The `text` and `citation_key` fields still refer to authorized source chunks, not graph edges.

## Traversal diagnostics

Safe diagnostics include seed count, depth, path/node/relationship/support counts, filtered
and truncated counts, query-template version, schema/model/resolver versions, timing, retry,
and degraded state. They never include raw graph dumps, source bodies, generated Cypher, or
secrets.

## Error handling

- 400: invalid bounded graph option
- 401/403: missing authentication or permission
- 404: no authorized entity/document or deliberately undisclosed resource
- 409: contribution/resolution concurrency conflict
- 422: invalid extraction/review state or schema
- 429: graph retrieval/provider budget exceeded
- 503: Neo4j required dependency unavailable; optional graph retrieval may use vector-only mode
  only when the profile permits a visibly recorded degraded response
