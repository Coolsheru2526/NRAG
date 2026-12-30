# Implementation Plan: Platform Foundation

**Branch**: `001-platform-foundation` | **Date**: 2026-12-28 | **Spec**: [spec.md](./spec.md)

## Summary

Establish a secure, multi-tenant platform foundation with modular backend and frontend shells.
The backend will use FastAPI, Python 3.12+, Pydantic, SQLAlchemy 2.x, Alembic, PostgreSQL, and
Redis. Authentication uses opaque server-side sessions, with tenant scope and RBAC resolved
from trusted membership data. PostgreSQL stores durable platform records; Redis stores cache,
session, rate-limit, and transient job-state data only.

The frontend will use Next.js App Router, TypeScript, Tailwind CSS, and shadcn/ui. It will
provide typed API access, authentication-aware routing, tenant selection, and a minimal
accessible workspace shell. This feature deliberately excludes document content ingestion,
graph extraction, retrieval, and agent execution; it defines extension interfaces for those
later features.

## Technical Context

**Language/Version**: Python 3.12+ and TypeScript 5.x on a current Node.js LTS release

**Primary Dependencies**: FastAPI; Pydantic 2.x; SQLAlchemy 2.x; Alembic; PostgreSQL driver;
Argon2 password hashing; Redis client; pytest and HTTP integration tooling; Next.js App Router;
Tailwind CSS; shadcn/ui; generated or shared TypeScript API types

**Storage**: PostgreSQL for durable records and Redis for sessions, cache, rate limits, and
transient operational state

**Testing**: pytest for unit, repository, service, security, migration, and API tests;
frontend type checking, linting, component tests, and end-to-end smoke tests where supported

**Target Platform**: Container-friendly Linux deployment; browser access; reproducible local
development on contemporary Windows, macOS, or Linux workstations

**Project Type**: Web application with modular backend service and Next.js frontend

**Performance Goals**: Liveness/readiness responses within 2 seconds under normal local
conditions; sign-in-to-workspace flow under 30 seconds; foundation test suite under 15 minutes
on a documented standard developer workstation

**Constraints**: Tenant isolation and authorization are release gates; all tenant queries carry
trusted tenant scope; no plaintext passwords or committed secrets; bounded list pagination;
safe audit data; no source ingestion, graph, agent, or advanced retrieval implementation

**Scale/Scope**: Foundation for multi-tenant enterprise use, including multiple memberships per
user, tenant administration, core lifecycle metadata, conversations, audit, and operations

## Constitution Check

*GATE: Passed before Phase 0; re-evaluated after Phase 1 design.*

| Constitution requirement | Plan compliance |
|---|---|
| Modular architecture | Backend is split into API, auth, tenant, identity, document, ingestion, conversation, audit, database, and platform modules. Frontend is separated from backend contracts. |
| Explicit interfaces and no circular dependencies | Routes call services; services use repositories and ports. Extension points use protocols and never depend on future ingestion or retrieval modules. |
| Domain logic outside route/UI components | Route handlers perform validation and orchestration only; authorization, transitions, and business rules live in services. |
| Enterprise security | Opaque sessions, Argon2 hashing, RBAC, least privilege, trusted tenant context, tenant-scoped repositories, PostgreSQL enforcement, and safe audit data are mandatory. |
| Tenant isolation | Every tenant-owned query receives a validated tenant UUID. Composite keys/indexes and PostgreSQL row-level security provide defense in depth. |
| Secrets and parameterized queries | Configuration comes from environment providers; SQLAlchemy parameters are used exclusively; no raw model-generated queries are accepted. |
| Reliable ingestion | This feature stores ingestion metadata only. It publishes extension ports and lifecycle records without processing source files. |
| Knowledge graph and retrieval integrity | No graph or retrieval execution is in scope. Future extension ports preserve tenant, provenance, source identity, and permission context. |
| Agent reliability | No agent execution is in scope. No agent dependency is added. |
| Memory governance | Conversation records are tenant-scoped; this feature does not classify messages as long-term memory. |
| Testing and evaluation | Unit, service, repository, migration, API, role-matrix, tenant-isolation, and frontend contract tests are planned as release gates. |
| Observability | Requests, audit events, migrations, authentication outcomes, and dependency readiness are traceable without logging secrets or message content. |
| Maintainability | Python type hints, Pydantic boundaries, focused modules, centralized configuration, ADRs, migrations, and reproducible local setup are required. |
| Frontend quality | Typed contracts, accessible components, protected routes, meaningful operational states, and no unauthorized data rendering are required. |
| Delivery discipline | Scope is limited to the foundation and includes acceptance tests, documentation, migrations, diff review, and relevant checks. |

No justified violations are required.

## Project Structure

### Documentation (this feature)

```text
specs/001-platform-foundation/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── contracts/
    ├── api-contract.md
    └── frontend-contract.md
```

### Source Code (repository root)

```text
apps/
├── backend/
│   ├── src/
│   │   └── nexus/
│   │       ├── api/
│   │       │   ├── dependencies/
│   │       │   ├── v1/
│   │       │   └── responses.py
│   │       ├── auth/
│   │       │   ├── models.py
│   │       │   ├── services.py
│   │       │   └── session.py
│   │       ├── tenants/
│   │       │   ├── models.py
│   │       │   ├── repositories.py
│   │       │   ├── schemas.py
│   │       │   └── services.py
│   │       ├── identity/
│   │       │   ├── models.py
│   │       │   ├── repositories.py
│   │       │   ├── schemas.py
│   │       │   └── services.py
│   │       ├── documents/
│   │       │   ├── models.py
│   │       │   ├── repositories.py
│   │       │   ├── schemas.py
│   │       │   └── services.py
│   │       ├── ingestion/
│   │       │   ├── models.py
│   │       │   ├── repositories.py
│   │       │   ├── schemas.py
│   │       │   ├── services.py
│   │       │   └── ports.py
│   │       ├── conversations/
│   │       │   ├── models.py
│   │       │   ├── repositories.py
│   │       │   ├── schemas.py
│   │       │   └── services.py
│   │       ├── audit/
│   │       │   ├── models.py
│   │       │   ├── repositories.py
│   │       │   ├── schemas.py
│   │       │   └── services.py
│   │       ├── database/
│   │       │   ├── base.py
│   │       │   ├── session.py
│   │       │   └── tenant_scope.py
│   │       ├── platform/
│   │       │   ├── config.py
│   │       │   ├── health.py
│   │       │   ├── observability.py
│   │       │   └── redis.py
│   │       └── main.py
│   ├── migrations/
│   │   ├── env.py
│   │   └── versions/
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   ├── api/
│   │   └── security/
│   └── pyproject.toml
├── frontend/
│   ├── app/
│   │   ├── (public)/sign-in/
│   │   ├── (protected)/
│   │   │   ├── layout.tsx
│   │   │   └── workspace/
│   │   ├── globals.css
│   │   └── layout.tsx
│   ├── components/
│   │   ├── auth/
│   │   ├── navigation/
│   │   └── ui/
│   ├── lib/
│   │   ├── api/
│   │   ├── auth/
│   │   └── contracts/
│   ├── tests/
│   └── package.json
├── docker-compose.yml
├── .env.example
└── docs/
    ├── adr/
    └── local-development.md
```

**Structure Decision**: A two-application web structure is selected because the browser shell
and service are deployed and tested independently while sharing documented contracts. Backend
modules own their models, repositories, schemas, and services; cross-module use occurs through
service or port interfaces. A dedicated repository layer is retained because tenant scoping is
a mandatory query boundary rather than optional route behavior.

## Design Decisions

### Authentication and trusted tenant context

- User passwords are stored only as Argon2 hashes with a unique per-user salt managed by the
  hashing library.
- Authentication creates a cryptographically random opaque session identifier. Only a hash of
  that identifier is persisted in Redis; the browser receives it in an HttpOnly, Secure,
  SameSite cookie.
- Session records hold user ID, active tenant ID, issued time, expiry, and revocation version.
  Database membership and user state are revalidated for protected operations.
- The active tenant comes from the session and is changed only through an explicit
  `switch-tenant` operation that verifies active membership. A caller-supplied tenant ID can
  never broaden session scope.
- Platform administrator authentication is the same mechanism; its separately assigned
  platform permission is not derivable from a tenant role.

### Authorization and tenant enforcement

- Permission checks are performed after loading authenticated principal and trusted tenant
  context, before service side effects.
- Every repository method for tenant-owned data requires a non-optional `tenant_id` argument.
- Repository statements include `tenant_id` predicates. PostgreSQL row-level security provides
  a second boundary using a request-local tenant setting established by the database session.
- Base tenant models include `tenant_id`, and composite uniqueness/indexes support efficient
  tenant-scoped access.
- Missing, inactive, or different tenant context produces a non-disclosing 403 or 404 according
  to the resource contract, never a cross-tenant object.
- A permission matrix maps tenant admin, knowledge manager, and user roles to explicit
  permissions. Services request permission names rather than hard-code role names.

### Service and migration lifecycle

- API routes map Pydantic request schemas to service commands and response schemas. They do
  not contain domain transitions, repository predicates, or audit policy.
- Services own state transitions, permission checks, orchestration, and audit emission.
- Repositories own SQLAlchemy statements and transaction-safe persistence.
- SQLAlchemy unit-of-work boundaries are request-scoped; a service commits only through the
  transaction coordinator. Audit events and business mutations share the same transaction.
- Alembic revisions create tables, constraints, enum/check policies, tenant indexes, foreign
  keys, and row-level security functions/policies in dependency order.
- Migration tests apply all revisions to an empty database and downgrade/upgrade at least once.

### Extension points

- `IngestionDispatcher` is a port accepting an immutable document tenant/source reference and
  idempotency key. This feature supplies a recording/no-op implementation; later ingestion owns
  execution.
- `DocumentLifecyclePublisher` exposes safe lifecycle events for future chunking, vector
  indexing, and graph workflows without importing those systems.
- `PermissionContext` is the normalized authorization value passed to future retrieval and
  graph services.
- `AuditSink` accepts structured audit events so additional compliance destinations can be
  registered without changing domain services.
- No ingestion adapter, model runner, graph driver, retrieval engine, or agent framework is
  included in this feature.

### API and frontend contracts

- The public contract is versioned under `/api/v1`; OpenAPI is the canonical backend contract.
- Responses use one envelope shape for successes and one safe error shape. Lists use bounded
  offset pagination initially: page 1..N and size 1..100, with total and page metadata.
- Cursor pagination can be added as an additive later contract if volume warrants it.
- TypeScript client methods and models are generated from or validated against the OpenAPI
  contract before build.
- Next.js middleware redirects unauthenticated protected routes, while server components and
  backend calls independently verify session authority.

## Phase 0 Research

See [research.md](./research.md). It records the selected session model, authorization
strategy, tenant enforcement, lifecycle, pagination, testing, frontend state, and extension
boundaries. All planning decisions are resolved.

## Phase 1 Design

- Durable entities, indexes, constraints, and lifecycle transitions: [data-model.md](./data-model.md)
- Versioned HTTP operations and response/error contracts: [contracts/api-contract.md](./contracts/api-contract.md)
- Frontend state and route contracts: [contracts/frontend-contract.md](./contracts/frontend-contract.md)
- Validation procedure: [quickstart.md](./quickstart.md)

### Post-design Constitution Check

The design passes all applicable gates. Tenant scope is mandatory in service and repository
contracts and in database enforcement. RBAC is permission-based, domain rules are outside
routes, all persistence is migrated, audit and readiness are observable, frontend contracts are
typed, and no out-of-scope ingestion, retrieval, graph, or agent processing is introduced.

## Complexity Tracking

No constitution violations or exception justifications are required.
