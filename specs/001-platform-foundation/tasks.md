# Tasks: Platform Foundation

**Input**: Design documents from `/specs/001-platform-foundation/`

**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md,
contracts/api-contract.md, contracts/frontend-contract.md, quickstart.md

**Tests**: Required by the feature specification and by the user request. Tests are organized
with the story they prove and must fail before the corresponding implementation is completed.

**Organization**: Tasks are grouped by user story so each story can be implemented, tested, and
delivered independently after the foundational phase.

## Format: `- [ ] [TaskID] [P?] [Story?] Description`

- **[P]**: Can run in parallel because it touches different files and has no incomplete
  prerequisite
- **[Story]**: Maps to US1-US5 in spec.md
- Every task includes an exact file path and an observable completion criterion

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize the planned backend, frontend, local services, and shared tooling.

- [ ] T001 Create the planned `apps/backend/src/nexus`, `apps/backend/migrations`, `apps/backend/tests`, `apps/frontend`, and `docs` package tree in `apps/`; completion: every path in plan.md exists and contains its package marker or README where appropriate.
- [ ] T002 Initialize the Python 3.12 project dependencies for FastAPI, Pydantic 2.x, SQLAlchemy 2.x, Alembic, PostgreSQL, Redis, Argon2, pytest, and development tooling in `apps/backend/pyproject.toml`; completion: the project resolves and locks without dependency conflicts.
- [ ] T003 [P] Configure Python linting, formatting, typing, pytest paths, and coverage options in `apps/backend/pyproject.toml`; completion: empty baseline checks run successfully with documented commands.
- [ ] T004 [P] Initialize the Next.js App Router TypeScript project with Tailwind CSS and shadcn/ui dependencies in `apps/frontend/package.json`; completion: the application can start and type-check in its skeleton state.
- [ ] T005 [P] Configure frontend lint, test, type-check, and formatting scripts in `apps/frontend/package.json`; completion: each script resolves and can run against the empty baseline.
- [ ] T006 Create PostgreSQL and Redis services, health checks, named volumes, and safe environment wiring in `docker-compose.yml`; completion: both services reach healthy state without application secrets in the file.
- [ ] T007 Create placeholder-only backend/frontend runtime configuration in `.env.example`; completion: all required values are named and documented while active credentials are absent.
- [ ] T008 [P] Add generated Python, Node, local environment, coverage, and secret artifacts to `.gitignore`; completion: a local `.env`, caches, virtual environments, build output, and coverage artifacts are ignored.
- [ ] T009 [P] Create shared developer command notes for backend, frontend, migrations, and Compose services in `docs/local-development.md`; completion: a clean workstation can follow the documented command sequence without prior repository knowledge.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Establish configuration, database, Redis, API envelopes, authorization, audit, and
test infrastructure required by all user stories.

**CRITICAL**: No user story implementation begins until this phase passes.

- [ ] T010 Implement typed centralized environment validation for database, Redis, session, cookie, CORS, Argon2, and pagination settings in `apps/backend/src/nexus/platform/config.py`; completion: invalid or missing required configuration fails at startup with a safe explicit error.
- [ ] T011 [P] Implement the SQLAlchemy async engine/session factory and request-scoped transaction unit of work in `apps/backend/src/nexus/database/session.py`; completion: commits, rollbacks, and session cleanup are deterministic and testable.
- [ ] T012 [P] Implement the SQLAlchemy declarative base, UUID helper, UTC timestamp mixins, version mixins, and enum naming in `apps/backend/src/nexus/database/base.py`; completion: all model classes can reuse the canonical persistence primitives.
- [ ] T013 Implement trusted request-local PostgreSQL tenant context handling and prevention of arbitrary tenant setting in `apps/backend/src/nexus/database/tenant_scope.py`; completion: the connection setting can be applied only through the trusted bootstrap service and is cleared after each transaction.
- [ ] T014 Initialize Alembic using the async metadata/session configuration in `apps/backend/migrations/env.py`; completion: `alembic check` recognizes all registered models and can connect through centralized configuration.
- [ ] T015 Create the initial Alembic revision structure and seed version metadata in `apps/backend/migrations/versions/0001_platform_foundation.py`; completion: the revision is ordered, reversible, and has no handwritten source-schema divergence.
- [ ] T016 Implement the shared Pydantic pagination/filter request validators with page 1..N, size 1..100, allow-listed filters, and stable sort input in `apps/backend/src/nexus/api/query.py`; completion: valid inputs deserialize and invalid inputs raise consistent 422 details.
- [ ] T017 [P] Implement versioned success, list, and safe error response schemas in `apps/backend/src/nexus/api/responses.py`; completion: response types match `contracts/api-contract.md` and exclude internal exception or secret fields.
- [ ] T018 [P] Implement global request IDs, safe validation errors, conflict mapping, and non-sensitive exception translation in `apps/backend/src/nexus/api/error_handlers.py`; completion: every mapped error uses the contract envelope and stable safe status behavior.
- [ ] T019 [P] Implement Redis client lifecycle, Redis health probing, and timeout-safe operations in `apps/backend/src/nexus/platform/redis.py`; completion: unavailable Redis is surfaced explicitly without silent in-memory fallback.
- [ ] T020 [P] Implement permission names and the immutable `PermissionContext` contract in `apps/backend/src/nexus/auth/permissions.py`; completion: services can request named permissions without coupling to route or role names.
- [ ] T021 [P] Implement `require_authenticated`, `require_tenant`, and `require_permission` FastAPI dependency skeletons in `apps/backend/src/nexus/api/dependencies/authorization.py`; completion: missing principal, tenant context, and permission produce non-disclosing 401/403 behavior.
- [ ] T022 [P] Implement the request-scoped audit command/value contract and redaction helpers in `apps/backend/src/nexus/audit/schemas.py`; completion: only allow-listed non-secret context can enter an audit event.
- [ ] T023 Implement the append-only audit repository and same-transaction write boundary in `apps/backend/src/nexus/audit/repositories.py`; completion: mutation transactions can persist audit records and the service interface exposes no update/delete operation.
- [ ] T024 Implement the audit service for success, denial, and failure events in `apps/backend/src/nexus/audit/services.py`; completion: sensitive operations can emit actor, tenant, target, outcome, reason, and trace without message/document bodies.
- [ ] T025 [P] Implement structured logging and trace-context setup without sensitive content in `apps/backend/src/nexus/platform/observability.py`; completion: request, audit, database, and Redis diagnostics share a request ID while redacting secrets.
- [ ] T026 Create the FastAPI application, versioned router, CORS, exception, and middleware wiring in `apps/backend/src/nexus/main.py`; completion: `/api/v1` is mounted and all global dependencies resolve at startup.
- [ ] T027 Create backend test database, Redis, transaction, and API-client fixtures in `apps/backend/tests/conftest.py`; completion: tests receive isolated tenants/databases and Redis namespaces that clean up deterministically.
- [ ] T028 [P] Create frontend typed API envelope, error, pagination, and principal contracts in `apps/frontend/lib/contracts/platform.ts`; completion: the types match `contracts/frontend-contract.md` and compile under strict TypeScript.
- [ ] T029 [P] Create the backend response/filter contract tests in `apps/backend/tests/unit/test_api_contracts.py`; completion: tests fail until success, list, error, pagination, and allow-list behavior match the contracts.
- [ ] T030 [P] Create tenant-scope dependency unit tests in `apps/backend/tests/security/test_tenant_scope.py`; completion: forged or missing tenant scope is rejected and the trusted database session context is mandatory.
- [ ] T031 Run an empty-schema migration upgrade/downgrade/upgrade test in `apps/backend/tests/integration/test_migrations.py`; completion: all revisions apply, roll back, and reapply without manual intervention.

**Checkpoint**: Configuration, persistence, Redis, common contracts, authorization dependencies,
audit boundaries, and test fixtures are complete.

---

## Phase 3: User Story 1 - Establish and isolate tenants (Priority: P1) MVP

**Goal**: Create and administer tenant workspaces with immutable tenant ownership and
release-blocking cross-tenant isolation.

**Independent Test**: Create two tenants and attempt cross-tenant list/read/update/deactivate
operations; Tenant A can manage only Tenant A and sees no Tenant B resource.

### Tests for User Story 1

- [ ] T032 [P] [US1] Create tenant repository isolation tests for create/list/get/update with two tenants in `apps/backend/tests/integration/test_tenant_repository.py`; completion: cross-tenant identifiers never return or mutate records and the tests initially fail before implementation.
- [ ] T033 [P] [US1] Create tenant/membership service tests for initial admin, last-admin, active membership, and role constraints in `apps/backend/tests/unit/test_tenant_service.py`; completion: all lifecycle invariants from the contracts are represented and initially fail.
- [ ] T034 [P] [US1] Create tenant contract/API tests for create, list, get, update, deactivate, and safe 403/404 behavior in `apps/backend/tests/api/test_tenants.py`; completion: the tenant endpoint matrix matches `contracts/api-contract.md` and initially fails.
- [ ] T035 [P] [US1] Create cross-tenant security tests for browser-forged tenant IDs and platform permission boundaries in `apps/backend/tests/security/test_tenant_isolation.py`; completion: every read/mutation/list vector is represented as a release-blocking case.

### Implementation for User Story 1

- [ ] T036 [P] [US1] Implement the Tenant model in `apps/backend/src/nexus/tenants/models.py` using constraints from [data-model.md](./data-model.md): `Tenant.id`, `Tenant.slug`, `Tenant.name`, `Tenant.status`, `Tenant.created_at`, `Tenant.updated_at`, and `Tenant.version`; completion: validation, uniqueness, status, timestamps, and optimistic version behavior match the cited fields.
- [ ] T037 [P] [US1] Implement the User model needed for tenant creation and membership in `apps/backend/src/nexus/identity/models.py` using [data-model.md](./data-model.md): `User.id`, `User.email`, `User.password_hash`, `User.display_name`, `User.status`, `User.last_authenticated_at`, `User.created_at`, `User.updated_at`, and `User.version`; completion: the model enforces the cited rules and never serializes `password_hash`.
- [ ] T038 [P] [US1] Implement Tenant Membership model constraints in `apps/backend/src/nexus/identity/models.py` using [data-model.md](./data-model.md): `Tenant Membership.id`, `Tenant Membership.tenant_id`, `Tenant Membership.user_id`, `Tenant Membership.role_id`, `Tenant Membership.status`, `Tenant Membership.invited_by_user_id`, `Tenant Membership.accepted_at`, `Tenant Membership.revoked_at`, `Tenant Membership.created_at`, `Tenant Membership.updated_at`, and `Tenant Membership.version`; completion: uniqueness, foreign keys, status, timestamps, and version behavior match the cited fields.
- [ ] T039 [P] [US1] Implement Role, Permission, and RolePermission model constraints in `apps/backend/src/nexus/identity/models.py` using [data-model.md](./data-model.md): `Role.id`, `Role.code`, `Role.name`, `Role.scope`, `RolePermission` assignments, `Permission.id`, `Permission.code`, and `Permission.description`; completion: role scope and immutable baseline permission assignments are persisted.
- [ ] T040 [US1] Add tenant, membership, role, permission, and user tables/constraints/indexes to `apps/backend/migrations/versions/0001_platform_foundation.py`; completion: migration creates all required foreign keys, uniqueness, checks, timestamps, and role seed records.
- [ ] T041 [US1] Add tenant row-level-security function and policies for every tenant-owned table to `apps/backend/migrations/versions/0001_platform_foundation.py`; completion: a database role without the matching trusted tenant setting cannot read another tenant.
- [ ] T042 [P] [US1] Implement Pydantic tenant request/response and pagination schemas in `apps/backend/src/nexus/tenants/schemas.py`; completion: all tenant routes consume typed input and expose only safe fields.
- [ ] T043 [P] [US1] Implement tenant repository methods requiring non-optional tenant or explicit platform scope in `apps/backend/src/nexus/tenants/repositories.py`; completion: every statement contains the canonical scope predicate and deterministic ordering.
- [ ] T044 [US1] Implement tenant membership repository queries and last-admin checks in `apps/backend/src/nexus/identity/repositories.py`; completion: membership operations are tenant-scoped, unique, and can atomically detect the last active tenant admin.
- [ ] T045 [US1] Implement tenant creation, profile update, deactivation, and initial administrator membership orchestration in `apps/backend/src/nexus/tenants/services.py`; completion: each permitted mutation is transactionally audited and invalid/deactivated states are rejected.
- [ ] T046 [US1] Implement tenant list/get/create/update/deactivate routes in `apps/backend/src/nexus/api/v1/tenants.py`; completion: every endpoint in the tenant contract returns the correct envelope/status and delegates domain work to services.
- [ ] T047 [US1] Add role and permission seed synchronization for baseline platform and tenant roles in `apps/backend/src/nexus/identity/seeds.py`; completion: repeated migration/startup runs are idempotent and seed definitions match data-model.md.
- [ ] T048 [US1] Add tenant audit events for create, update, deactivate, denied access, and initial membership in `apps/backend/src/nexus/tenants/services.py`; completion: each successful and denied operation emits the required safe audit outcome in the same transaction where applicable.
- [ ] T049 [US1] Validate US1 through the tenant API, repository, last-admin, and cross-tenant suites in `apps/backend/tests/api/test_tenants.py`; completion: T032-T035 pass and no Tenant A request can read or mutate Tenant B.

**Checkpoint**: Tenant CRUD, initial administration, trusted scope, and database defense in depth
work independently.

---

## Phase 4: User Story 2 - Authenticate and authorize by role (Priority: P1)

**Goal**: Provide secure password authentication, opaque tenant-aware sessions, tenant switching,
and enforceable RBAC.

**Independent Test**: Sign in as tenant admin, knowledge manager, and user; verify Argon2
password protection, role matrix, membership revocation, forged tenant denial, and session
termination.

### Tests for User Story 2

- [ ] T050 [P] [US2] Create password hashing/verification and no-plaintext-response unit tests in `apps/backend/tests/unit/test_passwords.py`; completion: valid credentials verify, wrong credentials fail, and hashes never equal or expose plaintext.
- [ ] T051 [P] [US2] Create Redis session create/read/rotate/revoke/expiry tests in `apps/backend/tests/integration/test_session_store.py`; completion: raw tokens are absent from Redis and expired/revoked sessions fail.
- [ ] T052 [P] [US2] Create login/logout/session/switch-tenant API tests in `apps/backend/tests/api/test_authentication.py`; completion: cookie attributes, generic credential errors, principal response, and tenant switch behavior match the contract.
- [ ] T053 [P] [US2] Create role-matrix and permission service tests for baseline roles in `apps/backend/tests/security/test_role_matrix.py`; completion: every permitted/forbidden role/action pair is represented and initially fails.
- [ ] T054 [P] [US2] Create membership-revocation/session invalidation security tests in `apps/backend/tests/security/test_session_revocation.py`; completion: revoked membership, disabled user, and security-version changes invalidate existing sessions.

### Implementation for User Story 2

- [ ] T055 [P] [US2] Implement Argon2 password hashing and verification behind a typed password service in `apps/backend/src/nexus/auth/passwords.py`; completion: cost parameters come from centralized configuration and plaintext is never returned or logged.
- [ ] T056 [P] [US2] Implement Auth Session serialization and Redis key hashing in `apps/backend/src/nexus/auth/session.py` using [data-model.md](./data-model.md): `Auth Session.session_hash`, `Auth Session.user_id`, `Auth Session.active_tenant_id`, `Auth Session.issued_at`, `Auth Session.expires_at`, `Auth Session.revoked_at`, and `Auth Session.security_version`; completion: raw browser tokens are not stored and every cited rule is enforced.
- [ ] T057 [US2] Implement session create/load/revoke/rotate and expiry operations in `apps/backend/src/nexus/platform/redis.py`; completion: all session operations are atomic enough for duplicate logout/rotation and use Redis TTL matching the session expiry.
- [ ] T058 [US2] Implement authentication service login, generic failure handling, principal loading, logout, and last-authenticated update in `apps/backend/src/nexus/auth/services.py`; completion: only valid active users/memberships receive sessions and every outcome is safely audited.
- [ ] T059 [US2] Implement trusted current principal resolution and session database revalidation in `apps/backend/src/nexus/api/dependencies/authentication.py`; completion: user status, membership, role, and security version are rechecked for protected operations.
- [ ] T060 [US2] Implement active-tenant selection and verified switch-tenant rotation in `apps/backend/src/nexus/auth/services.py`; completion: a tenant switch succeeds only for an active membership and invalidates the previous session context.
- [ ] T061 [US2] Implement permission resolution from membership, role, and role-permission assignments in `apps/backend/src/nexus/identity/services.py`; completion: effective permissions come from trusted data and are safe for repeated route checks.
- [ ] T062 [US2] Implement login/logout/session/switch-tenant endpoints and secure cookie handling in `apps/backend/src/nexus/api/v1/auth.py`; completion: cookie flags and response shapes match `contracts/api-contract.md`.
- [ ] T063 [US2] Implement login/session rate limiting through Redis in `apps/backend/src/nexus/api/dependencies/rate_limit.py`; completion: repeated attempts are bounded and rate-limit responses do not expose account existence.
- [ ] T064 [US2] Implement tenant membership list/invite/update role/revoke services with last admin protection in `apps/backend/src/nexus/identity/services.py`; completion: only tenant admins can mutate membership inside their trusted tenant.
- [ ] T065 [US2] Implement membership schemas and routes for invite/list/update/revoke in `apps/backend/src/nexus/api/v1/memberships.py`; completion: endpoints match the tenant membership contract and audit every mutation and denial.
- [ ] T066 [US2] Implement role/permission authorization guards in all tenant management service entry points in `apps/backend/src/nexus/tenants/services.py`; completion: platform and tenant permissions are distinct and tests prove no tenant role can create a tenant.
- [ ] T067 [US2] Implement CSRF protection for cookie-authenticated state changes in `apps/backend/src/nexus/api/dependencies/csrf.py`; completion: missing/invalid CSRF tokens are rejected while public read endpoints remain unaffected.
- [ ] T068 [US2] Add authentication, role, membership, and denied-access audit integration in `apps/backend/src/nexus/auth/services.py`; completion: sign-in/out, tenant switch, role changes, revocations, and denials create safe audit events.
- [ ] T069 [US2] Validate US2 through password, Redis, auth API, role-matrix, and revocation suites in `apps/backend/tests/security/test_role_matrix.py`; completion: all T050-T054 cases pass and no role or browser tenant value bypasses authorization.

**Checkpoint**: Secure sign-in, sessions, tenant switching, membership management, and RBAC work
independently with tenant isolation.

---

## Phase 5: User Story 3 - Manage core tenant records (Priority: P2)

**Goal**: Manage tenant-scoped document metadata, ingestion jobs, conversations, and messages
with lifecycle rules, pagination, idempotency, and provenance.

**Independent Test**: Create and list each record type, apply legal/illegal lifecycle changes,
repeat idempotent operations, and verify cross-tenant and role restrictions.

### Tests for User Story 3

- [ ] T070 [P] [US3] Create document model/repository/lifecycle tests in `apps/backend/tests/unit/test_document_lifecycle.py`; completion: allowed and forbidden transitions, optimistic versions, immutable tenant, and source uniqueness are covered.
- [ ] T071 [P] [US3] Create ingestion job idempotency and transition tests in `apps/backend/tests/unit/test_ingestion_job_lifecycle.py`; completion: repeated keys and illegal/cancelled/completed transitions are covered.
- [ ] T072 [P] [US3] Create conversation/message authorization and sequencing tests in `apps/backend/tests/integration/test_conversations.py`; completion: ownership, chronology, tenant scope, and permission behavior are represented.
- [ ] T073 [P] [US3] Create document/ingestion/conversation API contract tests in `apps/backend/tests/api/test_core_records.py`; completion: all list/create/read/update/ transition endpoints, pagination, and status codes match the contract.
- [ ] T074 [P] [US3] Create cross-tenant and RBAC tests for every core resource operation in `apps/backend/tests/security/test_core_record_isolation.py`; completion: Tenant B and forbidden-role fixtures are covered for every read and mutation.

### Implementation for User Story 3

- [ ] T075 [P] [US3] Implement the Document model in `apps/backend/src/nexus/documents/models.py` using [data-model.md](./data-model.md): `Document.id`, `Document.tenant_id`, `Document.owner_user_id`, `Document.source_id`, `Document.display_name`, `Document.content_type`, `Document.source_uri`, `Document.provenance`, `Document.status`, `Document.error_summary`, `Document.created_at`, `Document.updated_at`, and `Document.version`; completion: all cited field constraints, uniqueness, indexes, and enum lifecycle values are enforced.
- [ ] T076 [P] [US3] Implement the Ingestion Job model in `apps/backend/src/nexus/ingestion/models.py` using [data-model.md](./data-model.md): `Ingestion Job.id`, `Ingestion Job.tenant_id`, `Ingestion Job.document_id`, `Ingestion Job.idempotency_key`, `Ingestion Job.status`, `Ingestion Job.attempt_count`, `Ingestion Job.started_at`, `Ingestion Job.finished_at`, `Ingestion Job.error_summary`, `Ingestion Job.created_by_user_id`, `Ingestion Job.created_at`, `Ingestion Job.updated_at`, and `Ingestion Job.version`; completion: cited state, timestamps, key, count, and indexing rules are enforced.
- [ ] T077 [P] [US3] Implement the Conversation model in `apps/backend/src/nexus/conversations/models.py` using [data-model.md](./data-model.md): `Conversation.id`, `Conversation.tenant_id`, `Conversation.owner_user_id`, `Conversation.title`, `Conversation.status`, `Conversation.created_at`, `Conversation.updated_at`, `Conversation.last_message_at`, and `Conversation.version`; completion: cited scope, length, status, timestamp, and version constraints are enforced.
- [ ] T078 [P] [US3] Implement the Message model in `apps/backend/src/nexus/conversations/models.py` using [data-model.md](./data-model.md): `Message.id`, `Message.tenant_id`, `Message.conversation_id`, `Message.author_user_id`, `Message.role`, `Message.content`, `Message.sequence`, and `Message.created_at`; completion: cited scope, role, content, ordering, and uniqueness constraints are enforced.
- [ ] T079 [US3] Add document, ingestion job, conversation, and message tables, indexes, checks, RLS, and foreign keys to `apps/backend/migrations/versions/0001_platform_foundation.py`; completion: all US3 model constraints are represented and migration reversibility remains valid.
- [ ] T080 [P] [US3] Implement tenant-scoped document repository list/get/create/update and optimistic version predicates in `apps/backend/src/nexus/documents/repositories.py`; completion: every query requires tenant scope and deterministic pagination.
- [ ] T081 [P] [US3] Implement tenant-scoped ingestion-job repository operations, idempotency lookup, and version predicates in `apps/backend/src/nexus/ingestion/repositories.py`; completion: duplicate keys return the existing job and cross-tenant records remain inaccessible.
- [ ] T082 [P] [US3] Implement conversation and message repositories with stable ordering and tenant-scoped message sequencing in `apps/backend/src/nexus/conversations/repositories.py`; completion: messages preserve monotonic sequence within a conversation and every query is tenant-scoped.
- [ ] T083 [P] [US3] Implement document create/update/transition Pydantic schemas in `apps/backend/src/nexus/documents/schemas.py`; completion: request and response schemas enforce cited constraints and never allow tenant or lifecycle override fields.
- [ ] T084 [P] [US3] Implement ingestion job schemas and idempotent transition request models in `apps/backend/src/nexus/ingestion/schemas.py`; completion: request fields and safe response fields match the API and data-model contracts.
- [ ] T085 [P] [US3] Implement conversation/message schemas and paginated list models in `apps/backend/src/nexus/conversations/schemas.py`; completion: message role/content and ordering contract validation is enforced.
- [ ] T086 [US3] Implement document lifecycle transition policy and service orchestration in `apps/backend/src/nexus/documents/services.py`; completion: only transitions listed in data-model.md succeed and each mutation is audited with optimistic conflict handling.
- [ ] T087 [US3] Implement ingestion job creation, transition, cancel, and safe retry behavior in `apps/backend/src/nexus/ingestion/services.py`; completion: idempotent creation and allowed state transitions complete without actual content processing.
- [ ] T088 [P] [US3] Implement the `IngestionDispatcher` and `DocumentLifecyclePublisher` ports plus recording/no-op adapters in `apps/backend/src/nexus/ingestion/ports.py`; completion: later ingestion features can integrate without coupling this feature to execution.
- [ ] T089 [US3] Implement conversation creation/update/read and message append services in `apps/backend/src/nexus/conversations/services.py`; completion: authorization, owner/admin visibility, sequence allocation, and audit integration are transactionally enforced.
- [ ] T090 [US3] Implement document CRUD and transition endpoints in `apps/backend/src/nexus/api/v1/documents.py`; completion: create/list/get/update/transition behavior and safe statuses match `contracts/api-contract.md`.
- [ ] T091 [US3] Implement ingestion job create/list/get/transition/cancel endpoints in `apps/backend/src/nexus/api/v1/ingestion_jobs.py`; completion: idempotency, safe error details, and 202/409 behavior match the contract.
- [ ] T092 [US3] Implement conversation/message endpoints in `apps/backend/src/nexus/api/v1/conversations.py`; completion: list, read, update, and message append routes enforce role and tenant scope.
- [ ] T093 [P] [US3] Implement shared list filter/sort registries for documents, jobs, conversations, messages, memberships, tenants, and audit in `apps/backend/src/nexus/api/query.py`; completion: unknown fields are rejected and every permitted list is bounded and deterministic.
- [ ] T094 [US3] Add tenant and role permission guards to every US3 repository service entry point in `apps/backend/src/nexus/api/dependencies/authorization.py`; completion: cross-tenant and forbidden-role API tests return non-disclosing 403/404 and no data changes.
- [ ] T095 [US3] Add safe audit events for core record create/update/transition/cancel/message operations in `apps/backend/src/nexus/audit/services.py`; completion: sensitive operations are attributable without recording source/message content.
- [ ] T096 [US3] Validate US3 through unit, API, integration, and security suites in `apps/backend/tests/api/test_core_records.py`; completion: T070-T074 pass, idempotency is proven, and every lifecycle/pagination/authorization rule is enforced.

**Checkpoint**: All core tenant records, lifecycle metadata, ordered messages, pagination, and
idempotent jobs are independently testable and secure.

---

## Phase 6: User Story 4 - Operate and administer the platform safely (Priority: P2)

**Goal**: Provide safe health/readiness, observable audit review, response consistency, and
release-blocking authorization evidence.

**Independent Test**: Stop/start PostgreSQL and Redis, exercise sensitive operations, and prove
that authorized audit review succeeds while unauthorized review fails safely.

### Tests for User Story 4

- [ ] T097 [P] [US4] Create Audit Event model/repository append-only and redaction tests in `apps/backend/tests/unit/test_audit.py`; completion: updates/deletes are unavailable and secret/content fields are rejected.
- [ ] T098 [P] [US4] Create audit list/read authorization and filtering API tests in `apps/backend/tests/api/test_audit.py`; completion: tenant admin visibility and user denial cases match the contract.
- [ ] T099 [P] [US4] Create liveness/readiness dependency failure tests in `apps/backend/tests/api/test_health.py`; completion: PostgreSQL/Redis availability, timing, and safe diagnostics are covered.
- [ ] T100 [P] [US4] Create audit and health observability redaction tests in `apps/backend/tests/security/test_operational_redaction.py`; completion: connection strings, secrets, message bodies, and internal exception text are absent.

### Implementation for User Story 4

- [ ] T101 [US4] Implement the Audit Event model in `apps/backend/src/nexus/audit/models.py` using [data-model.md](./data-model.md): `Audit Event.id`, `Audit Event.tenant_id`, `Audit Event.actor_user_id`, `Audit Event.action`, `Audit Event.target_type`, `Audit Event.target_id`, `Audit Event.outcome`, `Audit Event.reason_code`, `Audit Event.context`, `Audit Event.trace_id`, and `Audit Event.occurred_at`; completion: all cited tenant, actor, action, target, outcome, redaction, and immutability rules are enforced.
- [ ] T102 [US4] Add the audit table, RLS policy, append-only protections, and required indexes to `apps/backend/migrations/versions/0001_platform_foundation.py`; completion: tenant/time, actor/time, and target lookups are indexed and update/delete protections are validated.
- [ ] T103 [US4] Implement the tenant-safe audit repository with bounded filters and deterministic ordering in `apps/backend/src/nexus/audit/repositories.py`; completion: every query requires tenant scope and supports actor/action/target/outcome/date filters.
- [ ] T104 [US4] Implement audit list/read Pydantic schemas in `apps/backend/src/nexus/audit/schemas.py`; completion: responses include safe fields only and never unrestricted context.
- [ ] T105 [US4] Implement audit list/read endpoints in `apps/backend/src/nexus/api/v1/audit.py`; completion: only authorized audit readers receive tenant-safe data and invalid filters return 422.
- [ ] T106 [US4] Implement PostgreSQL and Redis readiness probes plus process liveness in `apps/backend/src/nexus/platform/health.py`; completion: checks have bounded timeouts and return dependency category without host/credential detail.
- [ ] T107 [US4] Implement `/health/live` and `/health/ready` routes in `apps/backend/src/nexus/api/v1/health.py`; completion: liveness/readiness schemas and 200/503 behavior match the API contract.
- [ ] T108 [US4] Integrate readiness failure-safe behavior and startup dependency checks in `apps/backend/src/nexus/main.py`; completion: unavailable Redis/PostgreSQL is explicit in readiness while liveness remains process-local.
- [ ] T109 [US4] Implement an audit-outcome helper for denied authorization attempts in `apps/backend/src/nexus/api/dependencies/authorization.py`; completion: denials are traceable without serializing query payloads or another tenant's identifiers.
- [ ] T110 [US4] Validate US4 through audit, health, and redaction suites in `apps/backend/tests/api/test_health.py`; completion: T097-T100 pass and dependency failures expose no sensitive operational data.

**Checkpoint**: Operators can distinguish liveness/readiness and authorized users can review
safe audit history.

---

## Phase 7: User Story 5 - Start a local platform workspace (Priority: P3)

**Goal**: Deliver an accessible, authentication-aware Next.js App Router shell backed by typed
contracts and reproducible local setup.

**Independent Test**: Start the local environment, visit public/protected routes, sign in,
switch authorized tenants, and verify role-aware navigation and safe denied states.

### Tests for User Story 5

- [ ] T111 [P] [US5] Create frontend API-client contract/error/401 tests in `apps/frontend/tests/api-client.test.ts`; completion: envelope parsing, credentialed calls, safe errors, and anonymous transition behavior are covered.
- [ ] T112 [P] [US5] Create route middleware and protected-layout tests in `apps/frontend/tests/auth-routing.test.ts`; completion: anonymous protected access redirects and revoked sessions clear protected state.
- [ ] T113 [P] [US5] Create accessible sign-in, tenant switcher, navigation, and pagination component tests in `apps/frontend/tests/components.test.tsx`; completion: labels, keyboard access, loading/empty/error states, and role visibility are represented.
- [ ] T114 [P] [US5] Create an end-to-end local sign-in/workspace/tenant-switch smoke test in `apps/frontend/tests/e2e/workspace.spec.ts`; completion: the primary local journey succeeds and unauthorized deep links fail safely.

### Implementation for User Story 5

- [ ] T115 [P] [US5] Generate or validate TypeScript domain types from the backend OpenAPI contract in `apps/frontend/lib/contracts/generated.ts`; completion: strict type-check passes and generated types cover all minimum entities in `contracts/frontend-contract.md`.
- [ ] T116 [P] [US5] Implement the credentialed fetch client, CSRF header, response validation, and safe error mapper in `apps/frontend/lib/api/client.ts`; completion: only valid envelopes are returned and 401/403/404/409/422/429/503 are safely normalized.
- [ ] T117 [US5] Implement authentication session loading and client state transitions in `apps/frontend/lib/auth/state.ts`; completion: `AuthState` follows the contract and stores no session token, password, hash, or cross-tenant record.
- [ ] T118 [US5] Implement sign-in API actions and logout behavior in `apps/frontend/lib/auth/actions.ts`; completion: credentials are posted only to the versioned auth endpoint and failed login does not persist sensitive values.
- [ ] T119 [US5] Implement public sign-in route and accessible credential form in `apps/frontend/app/(public)/sign-in/page.tsx`; completion: keyboard-accessible validation and safe failure states are testable.
- [ ] T120 [US5] Implement public operational route in `apps/frontend/app/(public)/health/page.tsx`; completion: liveness/readiness state is shown without exposing connection details or credentials.
- [ ] T121 [US5] Implement authentication-aware route middleware in `apps/frontend/middleware.ts`; completion: protected paths redirect anonymous users while public sign-in/health paths remain available.
- [ ] T122 [US5] Implement the protected server layout with session validation, tenant switcher, role-aware navigation, and safe error boundary in `apps/frontend/app/(protected)/layout.tsx`; completion: no protected content renders before session validation.
- [ ] T123 [US5] Implement the tenant switcher against only authorized memberships in `apps/frontend/components/auth/tenant-switcher.tsx`; completion: arbitrary tenant IDs are not accepted and a switch refreshes trusted session state.
- [ ] T124 [P] [US5] Implement accessible sign-out and current-user display controls in `apps/frontend/components/auth/session-controls.tsx`; completion: logout clears protected UI state and active session without exposing tokens.
- [ ] T125 [P] [US5] Implement accessible base UI primitives required by the frontend contract in `apps/frontend/components/ui/`; completion: button, input, select, dialog, table, badge, toast, skeleton, and pagination have usable accessible states.
- [ ] T126 [US5] Implement the role-aware navigation component in `apps/frontend/components/navigation/workspace-nav.tsx`; completion: entries reflect safe permission data but route/backend authorization remains authoritative.
- [ ] T127 [US5] Implement the protected workspace overview with loading/empty/error states in `apps/frontend/app/(protected)/workspace/page.tsx`; completion: it displays safe principal and tenant context and no unauthorized content.
- [ ] T128 [US5] Implement a tenant administration skeleton with typed list/pagination state in `apps/frontend/app/(protected)/workspace/tenants/page.tsx`; completion: visibility reflects role and denied/invalid tenant operations map to safe UI states.
- [ ] T129 [US5] Implement document/job list skeletons with bounded filters and pagination in `apps/frontend/app/(protected)/workspace/documents/page.tsx`; completion: the page uses generated types and never renders unauthorized document data.
- [ ] T130 [US5] Implement conversation list/message shell placeholders in `apps/frontend/app/(protected)/workspace/conversations/page.tsx`; completion: only active tenant conversation contracts are consumed and message denial is safely displayed.
- [ ] T131 [US5] Implement audit review skeleton for authorized roles in `apps/frontend/app/(protected)/workspace/audit/page.tsx`; completion: unauthorized users do not see audit data and exposed fields exclude sensitive context.
- [ ] T132 [US5] Implement Tailwind tokens, global accessible styles, focus visibility, and skip link in `apps/frontend/app/globals.css`; completion: keyboard navigation and contrast states satisfy the component acceptance checks.
- [ ] T133 [US5] Validate the frontend through unit/component/e2e checks and protected deep-link scenarios in `apps/frontend/tests/e2e/workspace.spec.ts`; completion: T111-T114 pass and anonymous/revoked/unauthorized sessions render no protected records.

**Checkpoint**: The local authentication-aware frontend skeleton is usable, typed, accessible,
and backed by authoritative server authorization.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Finish documentation, extension boundaries, security review, and whole-feature
validation without expanding scope.

- [ ] T134 [P] Document local prerequisites, `.env` setup, Compose startup, migration, backend, frontend, testing, shutdown, and reset guidance in `docs/local-development.md`; completion: the quickstart can be followed on a clean workstation.
- [ ] T135 [P] Add architecture decision records for modular boundaries, opaque sessions, repository/RLS tenant enforcement, and frontend authorization in `docs/adr/`; completion: each decision states context, choice, consequences, and scope exclusions.
- [ ] T136 [P] Document API versioning, response envelopes, pagination, safe errors, and typed frontend client regeneration in `docs/api-contracts.md`; completion: backend and frontend contract workflows are reproducible.
- [ ] T137 [P] Implement and document no-op `AuditSink`, `IngestionDispatcher`, `DocumentLifecyclePublisher`, and `PermissionContext` extension adapters in `apps/backend/src/nexus/` relevant module ports; completion: later features have explicit interfaces with no graph/retrieval/ingestion implementation.
- [ ] T138 [P] Add centralized safe limits for page size, message length, password policy, Redis TTL, and request timeouts in `apps/backend/src/nexus/platform/config.py`; completion: invalid values fail at startup and no route hardcodes divergent limits.
- [ ] T139 [P] Add unit coverage for configuration, response envelopes, lifecycle policies, pagination, and redaction in `apps/backend/tests/unit/`; completion: those modules reach the project's documented minimum coverage with every failure case asserted.
- [ ] T140 [P] Add integration coverage for migration, transaction rollback, Redis outage, and PostgreSQL outage behavior in `apps/backend/tests/integration/`; completion: state consistency and safe readiness failure are verified.
- [ ] T141 Add the full role/action matrix to `apps/backend/tests/security/test_role_matrix.py`; completion: all baseline roles, platform admin, inactive membership, and tenant mismatch paths are automated release blockers.
- [ ] T142 Add the full cross-tenant operation matrix across tenants, memberships, documents, jobs, conversations, messages, and audit in `apps/backend/tests/security/test_tenant_isolation.py`; completion: every read, list, count, mutation, and transition denies other-tenant access without side effects.
- [ ] T143 Add password/session/cookie/CSRF/rate-limit security regression tests in `apps/backend/tests/security/test_authentication_security.py`; completion: plaintext, forged session, forged tenant, missing CSRF, and brute-force cases are release-blocking.
- [ ] T144 Run all backend lint, type, test, migration, and security commands from `apps/backend/pyproject.toml`; completion: the documented command set passes with no suppressed authorization or tenant-isolation failures.
- [ ] T145 Run frontend lint, type, unit, and e2e commands from `apps/frontend/package.json`; completion: all checks pass and protected-route regressions are absent.
- [ ] T146 Execute the complete validation sequence in `specs/001-platform-foundation/quickstart.md`; completion: clean configure/start/migrate/auth, tenant isolation, roles, records, health, frontend, and shutdown checks all meet expected outcomes.
- [ ] T147 Review every changed task implementation against constitution and spec requirements in `specs/001-platform-foundation/checklists/implementation.md`; completion: a signed checklist records module, security, tenant, tests, migrations, observability, and scope evidence with no unresolved violation.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 Setup**: No dependencies; T001-T009 may begin immediately, with [P] tasks parallel.
- **Phase 2 Foundational**: Depends on setup; blocks every user story.
- **US1 (Phase 3)**: Depends on Phase 2 and supplies tenant, identity, role, and membership
  persistence.
- **US2 (Phase 4)**: Depends on US1 identity/tenant/membership records and Phase 2 Redis/auth
  dependencies.
- **US3 (Phase 5)**: Depends on US1 tenant scope and US2 RBAC/session enforcement.
- **US4 (Phase 6)**: Can begin audit/health code after Phase 2, but end-to-end validation depends
  on US1-US3 sensitive operations.
- **US5 (Phase 7)**: Can scaffold after Phase 2 contracts exist; backend integration depends on
  US1-US4 routes.
- **Polish (Phase 8)**: Depends on all desired story increments and validation.

### User Story Dependencies

- **US1 (P1)**: Base MVP for all tenant-managed behavior.
- **US2 (P1)**: Consumes US1 tenants/memberships and supplies authorization used by later
  stories.
- **US3 (P2)**: Independently testable only after trusted tenant and RBAC context from US1/US2.
- **US4 (P2)**: Health can be tested independently; audit completeness is validated across US1-US3.
- **US5 (P3)**: Consumes stable contracts and authorization state from prior stories.

### Parallel Opportunities

- Phase 1 package/tooling tasks can run concurrently once T001 creates the directory tree.
- Phase 2 configuration, base model, API response, Redis, audit schema, observability, and
  frontend contract tasks are parallel after T010-T011 dependencies are respected.
- In each story, parallel [P] tests can be written together before implementation.
- Model/schema files marked [P] can be implemented concurrently, followed by service and route
  integration.
- US4 health-focused work and US5 frontend type/client work can proceed in parallel after Phase
  2 while backend story routes stabilize.

## Parallel Example: User Story 1

```text
Task: T032 "Tenant repository isolation tests in test_tenant_repository.py"
Task: T033 "Tenant service invariant tests in test_tenant_service.py"
Task: T034 "Tenant API contract tests in test_tenants.py"
Task: T035 "Cross-tenant forged-ID tests in test_tenant_isolation.py"
```

```text
Task: T036 "Tenant model with cited data-model constraints"
Task: T037 "User model with cited data-model constraints"
Task: T039 "Role/Permission models with cited data-model constraints"
Task: T042 "Tenant Pydantic schemas"
```

## Parallel Example: User Story 3

```text
Task: T075 "Document model"
Task: T076 "Ingestion Job model"
Task: T077 "Conversation model"
Task: T078 "Message model"
Task: T080-T082 "Tenant-scoped repositories"
Task: T083-T085 "Typed request/response schemas"
```

## Implementation Strategy

### MVP First (US1)

1. Complete Phase 1 and Phase 2.
2. Complete US1 models, migrations, services, routes, and release-blocking isolation tests.
3. Validate two-tenant CRUD and deactivation independently.
4. Do not proceed to US2 until US1's tenant-isolation checkpoint passes.

### Incremental Delivery

1. US1 establishes tenant and identity persistence.
2. US2 adds secure authentication and RBAC.
3. US3 adds document/job/conversation records and APIs.
4. US4 adds health/readiness and audit operations.
5. US5 adds the typed authentication-aware frontend shell.
6. Polish validates migrations, tests, docs, and constitution compliance.

### Parallel Team Strategy

With multiple implementers:

1. The team completes Setup and Foundational together.
2. Backend domain developer handles US1, while frontend and health contract work prepare only
   against stable interfaces.
3. After US1, one implementer completes US2 while another prepares US3 tests/models without
   violating US1/US2 dependencies.
4. US4 operational work and US5 UI assembly proceed in parallel once backend contracts are
   stable.
5. Security, migration, and full quickstart validation are shared release gates.

## Notes

- [P] identifies different files with no incomplete prerequisite.
- [USn] maps each implementation task to its acceptance story.
- Every task has an explicit completion criterion and exact path.
- Tests are written and observed failing before corresponding implementation.
- No task in this file implements ingestion processing, vector/graph retrieval, agent logic, or
  source deletion beyond the Feature 001 lifecycle metadata boundary.
