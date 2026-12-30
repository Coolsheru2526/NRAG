# API Contract: Platform Foundation

## Conventions

- Base path: `/api/v1`
- Content type: `application/json`
- Identifiers: UUID strings
- Times: UTC ISO-8601 strings
- Authentication: opaque session cookie marked HttpOnly, Secure, and SameSite.
- Tenant context: derived from the authenticated session. Browser-provided tenant IDs cannot
  override or broaden it.
- State-changing requests require CSRF protection.
- All unsafe model-generated code or dynamic query text is rejected.

## Success envelope

```json
{
  "data": {},
  "meta": {
    "request_id": "uuid-or-trace-id",
    "version": "v1"
  }
}
```

## List envelope

```json
{
  "data": [],
  "meta": {
    "request_id": "uuid-or-trace-id",
    "version": "v1",
    "pagination": {
      "page": 1,
      "size": 20,
      "total": 42,
      "pages": 3
    }
  }
}
```

## Error envelope

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "A safe actionable summary",
    "details": [],
    "trace_id": "uuid-or-trace-id"
  }
}
```

Validation details contain field names and safe messages. 403/404 responses do not reveal
cross-tenant resource existence. Secrets, password hashes, message bodies, and sensitive audit
context are never included.

## Pagination and filtering

All list endpoints accept `page` (default 1), `size` (default 20, maximum 100), `sort`, and
documented entity-specific `status` or date filters. Sort and filter fields are allow-listed.
Invalid values return 422. Stable ordering uses the selected sort plus record ID.

## Authentication

| Method | Path | Permission | Result |
|---|---|---|---|
| POST | `/auth/login` | Public | Set secure session cookie; return current principal |
| POST | `/auth/logout` | Authenticated | Revoke session and clear cookie |
| GET | `/auth/session` | Authenticated | Return principal, active tenant, roles, safe permissions |
| POST | `/auth/switch-tenant` | Active membership | Validate membership, switch active tenant, rotate session |

Login request contains normalized email and password. Login response never returns session
material or password hash. Rate-limit and generic-credential-failure controls apply.

## Tenants and memberships

| Method | Path | Permission | Result |
|---|---|---|---|
| POST | `/tenants` | Platform tenant-create | Create tenant and initial tenant admin |
| GET | `/tenants` | Platform tenant-read or authenticated membership | List visible tenants |
| GET | `/tenants/{tenant_id}` | Active tenant admin/read or platform read | Return safe tenant profile |
| PATCH | `/tenants/{tenant_id}` | Tenant admin for active tenant | Update profile |
| POST | `/tenants/{tenant_id}/deactivate` | Platform tenant-deactivate | Deactivate tenant |
| POST | `/tenants/{tenant_id}/memberships` | Tenant membership-manage | Invite/add membership |
| GET | `/tenants/{tenant_id}/memberships` | Tenant membership-read | List tenant memberships |
| PATCH | `/tenants/{tenant_id}/memberships/{membership_id}` | Tenant membership-manage | Change role or revoke |

Every request containing `{tenant_id}` also verifies it equals trusted session context unless
the operation is a narrowly defined platform-level action.

## Documents

| Method | Path | Permission | Result |
|---|---|---|---|
| POST | `/documents` | document-create | Create tenant-owned metadata |
| GET | `/documents` | document-read | Paginated, filtered tenant list |
| GET | `/documents/{document_id}` | document-read | Tenant-scoped metadata |
| PATCH | `/documents/{document_id}` | document-update | Safe metadata update |
| POST | `/documents/{document_id}/transitions` | document-transition | Apply valid lifecycle transition |

Transition request contains target status and idempotency key. The response contains the
updated metadata and version. The contract does not accept file processing instructions.

## Ingestion jobs

| Method | Path | Permission | Result |
|---|---|---|---|
| POST | `/ingestion-jobs` | ingestion-create | Create idempotent job metadata |
| GET | `/ingestion-jobs` | ingestion-read | Paginated, filtered tenant list |
| GET | `/ingestion-jobs/{job_id}` | ingestion-read | Tenant-scoped job |
| POST | `/ingestion-jobs/{job_id}/transitions` | ingestion-manage | Apply valid job transition |
| POST | `/ingestion-jobs/{job_id}/cancel` | ingestion-manage | Request permitted cancellation |

Create accepts document ID and idempotency key. It produces an extension event but does not
process source content in this feature.

## Conversations and messages

| Method | Path | Permission | Result |
|---|---|---|---|
| POST | `/conversations` | conversation-create | Create tenant conversation |
| GET | `/conversations` | conversation-read | Paginated tenant/authorized list |
| GET | `/conversations/{conversation_id}` | conversation-read | Safe conversation metadata |
| PATCH | `/conversations/{conversation_id}` | conversation-update | Rename/archive as permitted |
| GET | `/conversations/{conversation_id}/messages` | conversation-read | Ordered authorized messages |
| POST | `/conversations/{conversation_id}/messages` | message-create | Append message with sequence |

Message and conversation responses preserve tenant, sequence, role, and timestamps. Message
content is included only where the current principal has permission.

## Audit

| Method | Path | Permission | Result |
|---|---|---|---|
| GET | `/audit-events` | audit-read | Paginated, filtered tenant audit records |
| GET | `/audit-events/{event_id}` | audit-read | Tenant-safe audit record |

Audit records are read-only in the public contract. Filters may include actor, action, target
type, outcome, and bounded date range.

## Operations

| Method | Path | Permission | Result |
|---|---|---|---|
| GET | `/health/live` | Public | Process liveness |
| GET | `/health/ready` | Public | PostgreSQL and Redis readiness |

Readiness failure returns a stable non-sensitive `unready` state and dependency category; it
does not expose connection strings, hostnames, or exception bodies.

## Primary response schemas

### Principal

```json
{
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "display_name": "Name",
    "status": "active"
  },
  "active_tenant": {
    "id": "uuid",
    "name": "Tenant"
  },
  "role": "tenant_admin",
  "permissions": ["document.read"]
}
```

### Document

```json
{
  "id": "uuid",
  "tenant_id": "uuid",
  "owner_user_id": "uuid",
  "source_id": "source-key",
  "display_name": "Handbook",
  "content_type": "application/pdf",
  "status": "ready",
  "provenance": {
    "origin_type": "manual"
  },
  "created_at": "2026-12-28T00:00:00Z",
  "updated_at": "2026-12-28T00:00:00Z",
  "version": 2
}
```

## Expected status handling

| Status | Use |
|---|---|
| 200 | Successful read or update |
| 201 | Successful creation |
| 202 | Accepted asynchronous metadata transition |
| 204 | Successful logout or operation with no body |
| 400 | Invalid state request |
| 401 | Missing or invalid session |
| 403 | Authenticated but forbidden |
| 404 | Missing or deliberately undisclosed resource |
| 409 | Lifecycle conflict or optimistic locking conflict |
| 422 | Schema, pagination, filter, or sort validation error |
| 429 | Authentication or request rate limit |
| 503 | Dependency unavailable |
