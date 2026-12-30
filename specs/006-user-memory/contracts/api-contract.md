# API Contract: User and Conversation Memory

## Conventions

- Base path: `/api/v1`
- Trusted Feature 001 tenant/user session required.
- Memory user/tenant scope comes from session, not request body.
- Responses contain safe metadata and current content only for the owner.
- Idempotency keys are required for mutations.

## Consent and policy

| Method | Path | Result |
|---|---|---|
| GET | `/memory/consent` | Current tenant/user consent and policy summary |
| PUT | `/memory/consent` | Grant/revoke allowed categories |
| GET | `/memory/policy` | Effective user-visible tenant memory policy |

Tenant administrators manage policy through a separately authorized tenant-policy operation.

## Review and correction

| Method | Path | Result |
|---|---|---|
| GET | `/memory` | Paginated active own-tenant memories |
| GET | `/memory/{memory_id}` | One own memory with provenance/status/expiry |
| POST | `/memory` | Explicitly create eligible preference/project context |
| PATCH | `/memory/{memory_id}` | Correct/supersede own memory |
| POST | `/memory/{memory_id}/conversation-only` | Revoke durable status while preserving allowed short-term behavior |

List filters are allow-listed by category/status/source/date/expiry. No cross-user count or
timing-visible identifier is returned.

## Retrieval for agent

Internal service contract, optionally exposed as restricted diagnostic:

```json
{
  "query": "current question",
  "conversation_id": "uuid",
  "limits": {"memories": 5, "summary_items": 1}
}
```

Response:

```json
{
  "data": {
    "memory_context": [
      {
        "memory_id": "uuid",
        "category": "preference",
        "content": "user-preference text",
        "result_type": "memory_non_evidence",
        "relevance": 0.81,
        "source": {"type": "conversation", "reference": "opaque"},
        "expires_at": "2027-03-28T00:00:00Z"
      }
    ]
  }
}
```

Memory content is returned only to authorized agent execution and never as document citation.

## Deletion and expiration

| Method | Path | Result |
|---|---|---|
| DELETE | `/memory/{memory_id}` | Start one-memory deletion workflow |
| DELETE | `/memory/conversations/{conversation_id}` | Delete conversation-derived durable memory and governed short-term state |
| DELETE | `/memory` | Delete all memories for trusted tenant/user |
| GET | `/memory/deletions/{workflow_id}` | Safe per-layer progress |

Consent revocation may automatically start the policy-defined all-memory workflow.

Deletion response is 202 with workflow/layer status until all required representations are
complete. Repeated requests resume the existing idempotent workflow.

## Error handling

- 400/422: invalid bounded filters, category, or update
- 401/403: missing session or prohibited memory access
- 404: undisclosed own-record absence
- 409: optimistic version/consent/policy conflict
- 429: mutation or retrieval rate/budget limit
- 503: required checkpoint/PostgreSQL/Qdrant dependency unavailable

Errors never disclose another user's memory count, existence, or content.
