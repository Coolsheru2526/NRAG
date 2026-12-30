# Data Model: User and Conversation Memory

## Trusted Memory Scope

| Field | Type | Rules |
|---|---|---|
| tenant_id | UUID | Trusted authenticated active tenant |
| user_id | UUID | Trusted authenticated user |
| conversation_id | UUID | Optional trusted authorized conversation |

Scope is immutable during one operation and is not accepted from an untrusted payload.

## Memory Policy

| Field | Type | Rules |
|---|---|---|
| id, tenant_id | UUID | Required |
| version | int/string | Monotonic policy version |
| allowed_categories | list enum | Preference/project context initially |
| consent_required | bool | True by default |
| retention_days_by_category | map | Positive bounded values |
| max_memories, max_size | int | Positive bounded |
| deleted_within_hours | int | Completion target |
| created_at, updated_at | timestamp | UTC |

## Consent

| Field | Type | Rules |
|---|---|---|
| id | UUID | Primary key |
| tenant_id, user_id | UUID | Required; unique current scope |
| state | enum | `granted`, `revoked`, `not_requested` |
| version | int | Monotonic |
| categories | list enum | Allowed under this consent |
| granted_at, revoked_at | timestamp | Nullable state-dependent |
| source | string | Safe interaction/audit origin |

## Memory Candidate

Fields: id, trusted scope, conversation/source reference, category, normalized content, stability
score, sensitivity category, confidence, proposed source range, policy/consent version, decision
(`promote`, `conversation_only`, `reject`, `review`), reason code, and evaluation version.
Candidates are ephemeral unless promoted or retained briefly for safe audit/review.

## Structured Memory

| Field | Type | Rules |
|---|---|---|
| id | UUID | Stable primary key |
| tenant_id, user_id | UUID | Immutable scope |
| category | enum | Tenant-allowed category |
| content | text | Normalized bounded memory |
| source_type/reference | string | Conversation/run/user action |
| source_version/range | string | Provenance |
| status | enum | `active`, `superseded`, `expired`, `deleting`, `deleted` |
| version | int | Optimistic version |
| consent_version | int | Required |
| policy_version | string | Required |
| created_at, updated_at, expires_at | timestamp | Required under policy |

Index/unique key: `(tenant_id,user_id,id,version)` and active scope/query indexes.

## Conversation Summary

Fields: id, tenant/user/conversation IDs, covered message/run range, content digest, bounded
summary text, summary version, source first/last IDs and timestamps, status, created/updated
timestamps, and expiry. A summary is short-term unless separately promoted.

## Checkpoint Record

Compatible with the installed LangGraph checkpoint implementation. Required logical fields:
namespace, thread/conversation/run ID, checkpoint ID, parent ID, state reference, created time,
expiry, and tenant/user/conversation ownership. Durable checkpoint state excludes source
documents and is bounded/redacted where needed.

## Semantic Memory Point

Required payload:

```text
memory_id, memory_version, tenant_id, user_id, category, active,
consent_version, policy_version, expires_at, source_type, content_hash
```

Point ID is deterministic from tenant/user/memory/version and embedding provider fingerprint.
Payload never contains another user's IDs and collection identity is dedicated to memory, not
enterprise chunks.

## Memory Retrieval Result

Fields: memory ID/version, category, content, source metadata, relevance score, created/updated/
expires dates, scope, and `result_type=memory_non_evidence`. This type is rejected by document
evidence/citation models.

## Deletion Workflow

Fields: id, trusted scope, scope of request (`memory`, `conversation`, `all`), requested by,
consent revocation version, status, requested/completed timestamps, and safe audit fields.
Layer rows track `visibility`, `qdrant`, `structured`, `summary`, `checkpoint`, `cache`, and
`outbox` states, attempts, safe errors, and completion times.

## Synchronization Outbox

Fields: event ID, tenant/user/memory/version, event type (`upsert`, `invalidate`, `delete`),
deterministic point ID, state, attempts, safe error, and timestamps. The outbox makes semantic
index synchronization retryable without trusting Qdrant as authoritative.
