# Phase 0 Research: Platform Foundation

## Authentication and session storage

- **Decision**: Use opaque, cryptographically random server-side sessions stored in Redis,
  delivered through HttpOnly, Secure, SameSite cookies. Hash session identifiers at rest and
  store password hashes with Argon2.
- **Rationale**: Opaque sessions allow immediate revocation after membership or role changes,
  avoid exposing user claims to client modification, and use the requested Redis transient
  store without placing durable identity records there.
- **Alternatives considered**: Stateless bearer JWTs provide fewer storage dependencies but
  complicate immediate revocation and tenant-role changes. Plain cookies without server-side
  state cannot safely revoke sensitive sessions.

## Authorization model

- **Decision**: Model permissions as named capabilities and assign them through roles.
  Resolve effective permissions from active tenant membership in the service layer.
- **Rationale**: Services can enforce least privilege without hard-coding role names, and the
  model can evolve to finer permissions without changing the tenant isolation boundary.
- **Alternatives considered**: Hard-coded role checks are simpler but brittle. A single
  unrestricted administrator role weakens least privilege.

## Tenant enforcement

- **Decision**: Require trusted tenant context in every tenant-owned service and repository
  call, apply tenant predicates in every SQLAlchemy query, and add PostgreSQL row-level
  security as defense in depth.
- **Rationale**: Multiple independent controls satisfy the requirement that authorization and
  tenant scope be enforced beyond route handlers and UI state.
- **Alternatives considered**: Route-only checks are insufficient for jobs or internal
  services. Separate schemas per tenant increase operational and migration complexity.

## Password credential protection

- **Decision**: Use Argon2 for new password hashes with policy and cost parameters supplied by
  centralized configuration and tested at startup.
- **Rationale**: Argon2 is designed for password storage, includes salting, and exposes
  configurable memory/time costs.
- **Alternatives considered**: Fast unsalted hashes are unsuitable. PBKDF2 is viable but
  requires careful parameter tuning and offers less resistance to GPU or ASIC attacks.

## Database and transaction boundaries/

- **Decision**: Use SQLAlchemy 2.x typed mappings, async database sessions, PostgreSQL UUID
  keys, UTC timestamps, and request-scoped transactions coordinated by services.
- **Rationale**: The selected stack provides explicit transaction control, parameterized
  queries, typed mappings, and broad PostgreSQL support.
- **Alternatives considered**: Raw SQL is less maintainable for lifecycle models and increases
  the risk of inconsistent tenant predicates. A separate ORM adds unnecessary dependency
  complexity.

## Audit strategy

- **Decision**: Persist audit events in PostgreSQL in the same transaction as the protected
  business mutation or as an append-only denial event for rejected operations. Redact secrets
  and avoid conversation/document bodies.
- **Rationale**: Same-transaction audit prevents gaps between business changes and audit
  evidence while retaining queryable tenant history.
- **Alternatives considered**: Log-only audit is transient and difficult to authorize or retain.
  A separate asynchronous audit queue risks losing the event when infrastructure fails.

## Lifecycle transitions

- **Decision**: Define finite state transition tables for document and ingestion records in
  services, enforce optimistic locking through version fields, and require idempotency keys for
  retries.
- **Rationale**: Foundation metadata must behave predictably before real ingestion adapters are
  introduced and must prevent duplicate state changes.
- **Alternatives considered**: Free-form string states invite invalid transitions. Database
  triggers alone would obscure business policy from service tests.

## List contracts

- **Decision**: Use bounded offset pagination with page 1..N, size 1..100, deterministic
  `created_at,id` ordering, allow-listed filters, and allow-listed sort fields.
- **Rationale**: Offset pagination is sufficient for foundation-scale lists, is easy to
  validate consistently, and maps directly to user-facing page metadata.
- **Alternatives considered**: Cursor pagination is stronger at very large scale but adds
  complexity not needed by this feature. Unlimited lists violate predictable resource use.

## Frontend authentication and routing

- **Decision**: Next.js App Router route groups separate public and protected views. Middleware
  performs a lightweight unauthenticated redirect; server-side data access and the backend
  remain authoritative. A typed client consumes versioned envelopes.
- **Rationale**: The browser is never the sole authorization boundary, while the shell can
  provide immediate route and navigation feedback.
- **Alternatives considered**: Client-only protected routes can briefly disclose shell state and
  are unsuitable as authorization. Server-only routing would make interactive feedback harder.

## UI framework

- **Decision**: Use TypeScript, Tailwind CSS, and shadcn/ui for accessible primitives and a
  tokenized design layer.
- **Rationale**: This combination matches the requested skeleton, preserves typed contracts, and
  avoids shipping a monolithic custom component system.
- **Alternatives considered**: A separate component framework would duplicate the selected
  stack. Unstyled elements would add accessibility and consistency work.

## Local environment

- **Decision**: Docker Compose provides PostgreSQL and Redis only for this feature. Backend and
  frontend run through their project commands, with optional Compose profiles documented later.
- **Rationale**: This keeps dependencies reproducible without tightly coupling application
  development to container image builds.
- **Alternatives considered**: A fully containerized application is useful for deployment but
  slows the first foundation iteration and adds image maintenance not required for local
  validation.

## Future ingestion and retrieval boundary

- **Decision**: Add protocol interfaces for ingestion dispatch, lifecycle events, normalized
  permission context, and audit destinations. Do not implement source parsing, vector storage,
  graph extraction, retrieval, or generation.
- **Rationale**: Later modules gain stable contracts while this feature remains within scope.
  Tenant, provenance, source, and permission identity are carried through the boundary.
- **Alternatives considered**: Delaying interfaces risks later service coupling. Implementing
  ingestion now violates the feature boundary and constitution delivery discipline.
