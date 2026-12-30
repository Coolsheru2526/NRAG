# Feature Specification: User and Conversation Memory

**Feature Branch**: `006-user-memory`

**Created**: 2026-12-28

**Status**: Draft

**Input**: User description: "Provide governed short-term and long-term assistant memory that is
scoped to a tenant and user, selectively retained, reviewable, deletable, and separate from
enterprise document knowledge."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Continue an active conversation (Priority: P1)

A user asks a follow-up question in an active conversation and the assistant uses the minimum
recent state and summary needed to understand references without storing every message as
long-term memory.

**Why this priority**: Conversation continuity is the immediate user value and must operate
without turning temporary interaction state into durable personal records.

**Independent Test**: Run a multi-turn conversation, restart the workflow from saved state,
and verify continuity, conversation-only scope, bounded state, and no automatic durable-memory
creation for ordinary messages.

**Acceptance Scenarios**:

1. **Given** an active conversation has recent context, **When** the user sends a follow-up,
   **Then** the workflow receives only relevant recent state and current summary within the
   configured context limit.
2. **Given** an assistant run is interrupted, **When** the workflow resumes, **Then** the
   conversation state is restored without exposing another conversation or user.
3. **Given** ordinary messages and assistant answers, **When** the conversation completes,
   **Then** those messages are not automatically copied into long-term memory.
4. **Given** a conversation summary exists, **When** a later turn begins, **Then** the summary
   identifies its source range and update time and remains tenant/user/conversation scoped.

---

### User Story 2 - Remember stable user context appropriately (Priority: P1)

When a user explicitly consents to memory and policy permits it, the assistant stores only
stable, useful preferences or project context rather than transient or sensitive conversational
detail by default.

**Why this priority**: Selective durable memory improves continuity, but overcollection creates
privacy, retention, and tenant-governance risks.

**Independent Test**: Submit stable preferences, project context, transient details, sensitive
content, and conflicting statements under consented and non-consented states; verify
acceptance, rejection, updates, and policy decisions.

**Acceptance Scenarios**:

1. **Given** user consent and tenant policy allow long-term memory, **When** the user states a
   stable preference that passes memory eligibility, **Then** a reviewable structured memory
   is created with provenance and timestamps.
2. **Given** a user has not consented or tenant policy prohibits a memory category, **When**
   durable memory is considered, **Then** no long-term or semantic memory is stored.
3. **Given** a transient instruction or ordinary conversational exchange, **When** memory
   extraction runs, **Then** it remains short-term and is not promoted by default.
4. **Given** a new stable statement conflicts with an existing memory, **When** the update is
   evaluated, **Then** the existing memory is versioned, superseded, or retained as ambiguous
   rather than silently overwritten without provenance.

---

### User Story 3 - Retrieve relevant personal memory (Priority: P1)

For a new question, the assistant retrieves only the current user's relevant tenant-scoped
memories and combines them with short-term conversation state. Personal memory results remain a
separate context category from enterprise document evidence.

**Why this priority**: Relevant memory supports continuity only when it is isolated,
privacy-safe, and cannot be confused with organizational knowledge or citations.

**Independent Test**: Create relevant and irrelevant memories for multiple users and tenants,
then verify query relevance, strict scope filters, result bounds, and separation from document
retrieval.

**Acceptance Scenarios**:

1. **Given** the user has relevant active memory, **When** a new query is evaluated, **Then**
   bounded relevant memory is returned for the current tenant and user only.
2. **Given** other users have semantically similar memories, **When** retrieval runs, **Then**
   those memories are excluded before ranking and never appear in diagnostics.
3. **Given** memory and enterprise documents both match the query, **When** context is assembled,
   **Then** the two result sets remain separately labeled and memory is not treated as a
   document source citation.
4. **Given** an expired, deleted, revoked, or policy-disabled memory, **When** retrieval runs,
   **Then** it is excluded.

---

### User Story 4 - Review, correct, and delete memory (Priority: P1)

A user reviews their stored memories, corrects inaccurate items, deletes individual memories,
deletes all personal memories, or revokes consent. The operation is scoped to the user's active
tenant and covers all memory representations.

**Why this priority**: User control and complete deletion are required for consent, trust, and
governance.

**Independent Test**: Create structured and semantic representations, review them, update one,
delete one, revoke consent, and delete all; verify all layers and audit outcomes.

**Acceptance Scenarios**:

1. **Given** an authenticated user, **When** the user lists memory, **Then** only their
   tenant-scoped records are returned with type, source, dates, status, and expiration.
2. **Given** a user changes or corrects a memory, **When** the update succeeds, **Then** prior
   provenance and update time remain auditable and semantic retrieval uses the revised value.
3. **Given** a user deletes one memory, **When** deletion completes, **Then** its structured
   record and semantic representation are unavailable and no stale result can be retrieved.
4. **Given** a user revokes consent or requests tenant-wide personal memory deletion, **When**
   the request completes, **Then** all governed long-term and semantic memories for that
   user/tenant are removed or explicitly marked for deletion without exposing another user's
   data.

---

### User Story 5 - Enforce retention and tenant policy (Priority: P2)

Administrators define consent requirements, allowed memory categories, retention, expiration,
and maximum memory volume. The system enforces these policies and reports safe lifecycle
outcomes.

**Why this priority**: Personal memory must comply with enterprise controls and automatic
retention rather than accumulating indefinitely.

**Independent Test**: Apply multiple tenant policies, age test records to expiration, switch
consent state, and verify enforcement, expiration, review, and deletion reporting.

**Acceptance Scenarios**:

1. **Given** tenant policy defines allowed categories and retention, **When** a memory is
   proposed, **Then** policy and user consent are evaluated before durable storage.
2. **Given** a memory reaches expiration, **When** lifecycle processing runs, **Then** it is
   removed from retrieval and deleted according to policy within the defined completion window.
3. **Given** a new tenant policy is stricter, **When** a memory no longer qualifies, **Then**
   it is disabled from use and placed in the governed deletion or review workflow.
4. **Given** a retention operation fails in one representation, **When** it retries, **Then**
   only remaining work is repeated and the operation cannot be reported complete prematurely.

### Edge Cases

- The same user belongs to multiple tenants with different consent and retention policies.
- Consent is withdrawn while an agent run or memory retrieval is active.
- A user deletes a memory that is currently being summarized or indexed.
- A semantic memory lookup returns stale data after a structured update or deletion.
- A preference is ambiguous, transient, sensitive, conflicting, or explicitly requested only
  for the current conversation.
- The tenant disables one memory category but leaves others active.
- Conversation summary state becomes too long or summarizes unauthorized/sensitive content.
- The checkpoint store is unavailable while ordinary conversation records remain available.
- A user requests deletion by category, individual record, conversation, or all personal memory.
- Two concurrent updates target the same memory or the same source message.
- Expiration processing is delayed or retried after a partial failure.
- A memory contains document-derived enterprise content rather than personal preference or
  user-provided project context.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Memory MUST be scoped by trusted authenticated user and active tenant context.
- **FR-002**: A caller-supplied user or tenant identifier MUST never broaden memory scope.
- **FR-003**: The system MUST maintain short-term state for an active conversation with a
  bounded size and expiration.
- **FR-004**: Short-term state MUST support resumable workflow checkpoints and bounded
  conversation summaries.
- **FR-005**: Conversation summaries MUST identify source range or version, creation time, and
  update time.
- **FR-006**: The system MUST support durable structured memories for stable preferences,
  project context, and other tenant-approved categories.
- **FR-007**: The system MUST support semantic representations of eligible durable memories for
  relevance-based retrieval.
- **FR-008**: Long-term memory creation MUST require active user consent and tenant-policy
  allowance.
- **FR-009**: Tenant policy MUST define allowed categories, retention, consent requirements,
  maximum count or size, and deletion behavior.
- **FR-010**: The system MUST use an eligibility decision for every memory candidate and MUST
  record why it was stored or not stored.
- **FR-011**: Ordinary messages MUST not become long-term memory by default.
- **FR-012**: Transient, highly sensitive, contradictory, or unsupported personal details MUST
  not be automatically promoted to durable memory.
- **FR-013**: Users MUST be able to mark content as conversation-only when explicitly supported
  by the interaction.
- **FR-014**: Every durable memory MUST record source type/reference, user, tenant, category,
  consent version, policy version, creation time, update time, and status.
- **FR-015**: A semantic memory representation MUST reference exactly one authoritative
  structured memory or version.
- **FR-016**: A new query MUST retrieve only bounded, active, relevant memories for the current
  tenant and user.
- **FR-017**: Memory retrieval MUST apply tenant and user filters at the data-access boundary
  before candidates can be ranked.
- **FR-018**: Memory retrieval MUST remain a separate result category and contract from
  enterprise document retrieval.
- **FR-019**: Memory MUST not be used as a citation target for enterprise document facts.
- **FR-020**: Memory records MUST not be ingested into or mixed with enterprise knowledge
  collections by default.
- **FR-021**: Users MUST be able to list, review, correct, and delete their own tenant-scoped
  memories.
- **FR-022**: User corrections MUST version or supersede previous memory content and MUST
  update or invalidate its semantic representation.
- **FR-023**: Users MUST be able to delete one memory, a conversation's memories, or all
  long-term memories for a tenant/user pair.
- **FR-024**: Deletion MUST cover structured, semantic, checkpoint-derived, summary, and cached
  memory representations governed by the request.
- **FR-025**: Consent revocation MUST block new long-term creation and initiate deletion under
  the active tenant policy.
- **FR-026**: Each memory MUST have a retention policy, expiration time, or documented
  no-expiration exception based on category and tenant policy.
- **FR-027**: Expired, deleted, revoked, or policy-disabled memories MUST not be retrieved.
- **FR-028**: Expiration and deletion MUST be idempotent and track completion for every
  governed representation.
- **FR-029**: The system MUST not report deletion or expiration complete while any required
  representation remains active.
- **FR-030**: Memory create, update, review, consent, retrieval, expiration, and deletion
  actions MUST be auditable without logging sensitive memory content.
- **FR-031**: The system MUST isolate and revalidate consent and tenant membership before
  delivering memory to an agent run.
- **FR-032**: Policy updates and consent changes MUST take effect for subsequent retrieval and
  creation without requiring trust in stale browser state.
- **FR-033**: The feature MUST include tests for tenant/user isolation, consent, policy
  categories, relevance, selective persistence, review/correction, expiration, deletion,
  checkpoint resumption, and separation from enterprise retrieval.
- **FR-034**: Cross-user memory leakage, stale deleted-memory retrieval, and deletion
  incompleteness MUST block release.

### Key Entities *(include if feature involves data)*

- **Conversation State**: Bounded short-term workflow and conversation context, scoped to one
  tenant, user, and conversation.
- **Conversation Summary**: A bounded, versioned summary of a defined conversation range with
  source, creation, and update provenance.
- **Memory Candidate**: A proposed durable item classified by category, stability, sensitivity,
  consent/policy eligibility, and evidence.
- **Structured Memory**: The authoritative tenant/user-scoped long-term preference or project
  context with lifecycle, provenance, consent, policy, and timestamps.
- **Semantic Memory**: A searchable representation linked to exactly one authoritative structured
  memory version.
- **Memory Source**: The conversation, agent run, user action, or approved source that produced
  the memory.
- **Memory Policy**: Tenant-controlled consent, category, retention, size, expiration, and
  deletion rules.
- **Consent Record**: A versioned user decision for memory use within a tenant.
- **Memory Retrieval Result**: A separately labeled, relevance-ranked personal-memory context
  item, never a document citation.
- **Memory Deletion Workflow**: The tracked removal of structured, semantic, summary, checkpoint,
  and cached representations.
- **Memory Audit Event**: A safe record of a governed memory operation without exposing the
  memory's unnecessary content.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of cross-user and cross-tenant memory read, list, update, delete, and
  retrieval tests are denied without disclosure or mutation.
- **SC-002**: 100% of ordinary-message fixtures remain short-term and do not become long-term
  memory under the default policy.
- **SC-003**: 100% of non-consented or tenant-prohibited memory candidates are rejected before
  durable or semantic persistence.
- **SC-004**: 100% of returned memory search results belong to the current trusted user and
  tenant and are active under current consent/policy.
- **SC-005**: 100% of semantic memory results link to exactly one active authoritative
  structured memory version.
- **SC-006**: 100% of memory results remain separate from enterprise evidence and are absent
  from document citation fields.
- **SC-007**: 100% of tested memory deletions make the item unavailable immediately and complete
  removal from every required representation, or report a verifiable incomplete state.
- **SC-008**: 100% of memory records past their expiration are excluded from retrieval within
  the documented lifecycle processing window.
- **SC-009**: 95% of labeled relevant-memory queries return the intended stable memory in the
  top bounded set without reducing isolation correctness.
- **SC-010**: Users can review and identify the source, category, dates, and expiration of all
  their active memories in no more than two navigation steps.
- **SC-011**: 95% of conversation resumptions restore the required short-term state and summary
  within 2 seconds under the documented standard workload.
- **SC-012**: 100% of governed create, update, consent, review, expiration, and deletion
  operations produce a safe audit outcome with no sensitive memory content.

## Assumptions

- Feature 001 supplies authenticated tenant/user/conversation identity, RBAC, audit, and
  deletion foundations.
- Feature 005 consumes memory through a typed, separate memory interface and does not classify
  memory as citable enterprise evidence.
- Default user consent for durable memory is opt-in; short-term workflow state follows the
  conversation's approved operational retention.
- Initial durable memory categories are user preferences and explicit project context; health,
  financial, legal, credential, secret, or unsupported sensitive categories require a later
  reviewed policy or remain conversation-only.
- Default long-term retention is 90 days for eligible memories unless a tenant selects a
  shorter period or a category requires a stricter explicit policy.
- Conversation summaries contain bounded context and source-range provenance, not complete
  raw transcripts.
- Enterprise document knowledge, document facts, retrieval chunks, and graph relationships are
  outside the memory store unless a future tenant policy and specification explicitly govern
  such a capability.
