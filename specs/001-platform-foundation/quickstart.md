# Quickstart: Platform Foundation Validation

## Prerequisites

- Python 3.12+
- Current Node.js LTS
- Docker with Compose support
- A package manager selected by the repository for Python and Node dependencies
- No production credentials; copy placeholders from `.env.example`

## 1. Configure

```powershell
Copy-Item .env.example .env
```

Set local values for database, Redis, session cookie, password hashing, CORS, and application
URLs. The repository example must contain only placeholders. Never commit `.env`.

## 2. Start data services

```powershell
docker compose up -d postgres redis
docker compose ps
```

Expected: PostgreSQL and Redis report healthy. Readiness remains unavailable until backend
migrations and application startup complete.

## 3. Install and migrate

From `apps\backend`:

```powershell
uv sync
uv run alembic upgrade head
```

Expected: all migrations apply once without manual edits. Re-running `upgrade head` reports no
pending revision. Migration tests additionally validate a clean upgrade and a bounded
downgrade/upgrade cycle.

## 4. Start backend and frontend

From `apps\backend`:

```powershell
uv run uvicorn nexus.main:app --reload
```

From `apps\frontend`:

```powershell
npm install
npm run dev
```

Expected: the backend is available at its configured local origin, the frontend is available
at its configured local origin, and no origin permits credential exposure outside documented
local values.

## 5. Validate operations

- `GET /api/v1/health/live` returns `200` and a non-sensitive liveness result.
- `GET /api/v1/health/ready` returns `200` when PostgreSQL and Redis are healthy.
- Stopping Redis makes readiness report unavailable while liveness remains healthy.
- Login with valid local seeded credentials establishes an HttpOnly session and returns a
  safe principal matching the active tenant and role.
- Login with invalid credentials returns a uniform safe error and no session cookie.

## 6. Validate tenant isolation

Create Tenant A and Tenant B with distinct administrators, documents, jobs, conversations,
and audit events. As each tenant:

1. List and retrieve its own records.
2. Attempt to retrieve, update, transition, and delete records by IDs from the other tenant.
3. Attempt a list with a forged tenant identifier.
4. Switch tenant only when the authenticated user has active membership.

Expected: all own-tenant operations follow the role matrix, every cross-tenant operation returns
a non-disclosing 403/404, no cross-tenant data changes, and denials are audited.

## 7. Validate role enforcement

Run the role-matrix scenarios:

- Tenant admin can manage tenant membership and role assignments.
- Knowledge manager can create and update foundation document/job metadata.
- User can read permitted records and manage authorized conversations.
- No tenant role grants platform tenant creation.
- Platform admin can establish tenants but has no implicit access to tenant content.

Expected: every permitted operation succeeds and every denied operation fails at service and
repository boundaries.

## 8. Validate lifecycles and pagination

1. Create document metadata and apply allowed and invalid transitions.
2. Repeat a transition request with the same idempotency key.
3. Create an ingestion job and apply queued-to-running and terminal transitions.
4. Request pages, invalid sizes, unknown filters, and unknown sorts.

Expected: exactly one durable effect per accepted idempotent command; invalid transitions return
409; invalid list inputs return 422; pages contain at most 100 items and stable metadata.

## 9. Validate frontend shell

1. Open a protected route while signed out.
2. Sign in and open the workspace.
3. Switch among only authorized tenant memberships.
4. Try a protected deep link with a revoked session.

Expected: unauthenticated users are redirected; protected data is never rendered before
session validation; navigation reflects roles; revoked sessions become anonymous.

## 10. Run tests and quality checks

From `apps\backend`:

```powershell
uv run pytest
uv run pytest tests\security tests\integration tests\api
uv run alembic check
uv run ruff check
```

From `apps\frontend`:

```powershell
npm run lint
npm run typecheck
npm test
```

Expected: all checks pass, especially tenant-isolation and role-matrix tests. These failures
block feature completion.

## 11. Shutdown

```powershell
docker compose down
```

Data remains in named local volumes. Use the documented development reset command only when
test data is intentionally disposable.
