# API Contract: Advanced Hybrid Retrieval

## POST `/api/v1/retrieval/search`

Authenticated tenant user requests evidence.

Request:

```json
{
  "query": "user question",
  "profile": "interactive-default",
  "filters": {
    "document_ids": [],
    "source_types": [],
    "date_from": null,
    "date_to": null
  },
  "options": {
    "hyde": "auto",
    "multi_query": "auto",
    "max_results": 10,
    "include_diagnostics": false
  }
}
```

Allowed query, filter, result, and mode values are bounded. The caller cannot provide tenant,
principal ACL, publication state, or permission override fields.

Response:

```json
{
  "data": {
    "evidence": [
      {
        "chunk_id": "stable-id",
        "parent_id": "stable-id",
        "document_id": "uuid",
        "source_id": "uuid",
        "publication_id": "uuid",
        "text": "source-backed passage",
        "parent_context": "bounded section context",
        "source_ref": "document/page-or-location-reference",
        "location": {"page": 4},
        "citation_key": "doc-1-chunk-1",
        "scores": {"fused": 0.12, "reranked": 0.88},
        "provenance": {
          "publication_version": "version",
          "pipeline_version": "fingerprint",
          "retrieval_signals": ["original_dense", "original_sparse"]
        }
      }
    ],
    "result_count": 1
  },
  "meta": {
    "request_id": "trace-id",
    "configuration_version": "profile-version",
    "diagnostics": null
  }
}
```

Only source-backed passages appear in `evidence`. Generated hypothetical and expanded query
text cannot appear in any response field.

## Diagnostics

When explicitly authorized and requested:

```json
{
  "diagnostics": {
    "hyde": {"state": "used", "provider": "configured-provider", "duration_ms": 200},
    "query_expansion": {"state": "bypassed", "variant_count": 0},
    "signals": [
      {"kind": "original_dense", "candidate_count": 30, "duration_ms": 70},
      {"kind": "original_sparse", "candidate_count": 30, "duration_ms": 35}
    ],
    "fusion": {"rrf_k": 60, "input_count": 60, "output_count": 48},
    "reranking": {"provider": "bge-reranker-v2-m3", "input_count": 48, "degraded": false},
    "final": {"count": 10, "duration_ms": 820},
    "usage": {"tokens": 120, "estimated_cost": 0.001}
  }
}
```

Diagnostics exclude raw query, generated passage/variants, evidence text, vectors, secrets,
provider exception bodies, and sensitive filter values.

## Evaluation endpoint

Restricted operational users may start an approved versioned evaluation profile. Evaluation
returns aggregate quality, security, latency, token, and cost metrics. It never returns
unauthorized corpus contents.

## Error handling

- 400: malformed retrieval request or unsupported profile option
- 401: missing/invalid session
- 403: retrieval or diagnostic permission denied
- 404: no active authorized corpus or deliberately undisclosed resource
- 422: invalid bounded query/filter/limit fields
- 429: retrieval/provider budget exceeded
- 503: required base dense/sparse search unavailable

Optional HyDE, expansion, or reranker failure returns a successful degraded result when a safe
original-query or fused ranking remains available.
