# Feature Specification: NRAG1 Personal RAG POC

**Feature Branch**: `007-nrag1-poc`

**Created**: 2026-12-28

**Status**: Draft

**Input**: User description: "Create a short-build personal POC named NRAG1 that demonstrates the
advanced RAG techniques defined across Features 001-006 without requiring enterprise-scale
operations, while retaining basic security and a Next.js frontend."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Ingest a multimodal personal knowledge base (Priority: P1)

A user signs in to their personal workspace, uploads one supported source at a time, observes
processing, and receives a ready or failed result. The system preserves enough structure and
location information to support meaningful later citations.

**Why this priority**: A visible end-to-end ingestion flow is the minimum useful capability and
supplies every other POC workflow.

**Independent Test**: Upload one text document, one scanned/image-heavy document, and one short
audio/video file; verify validation, status, provenance, stable chunks, and retrieval visibility
only after successful indexing.

**Acceptance Scenarios**:

1. **Given** an authenticated workspace owner, **When** a supported file is uploaded within POC
   limits, **Then** a source record and asynchronous ingestion job are created without exposing
   a partially indexed source.
2. **Given** a scanned, image-rich, tabular, or audio/video source, **When** processing
   completes, **Then** recognized text, table or structure summaries, visual descriptions, or
   timestamped transcripts are retained with available source locations.
3. **Given** a repeated upload of identical content with the same idempotency identity,
   **When** it is accepted, **Then** no duplicate published chunk set is produced.
4. **Given** parsing, OCR, enrichment, embedding, or indexing fails, **When** the job ends,
   **Then** the user receives a safe failed status and the source remains unavailable to retrieval.
5. **Given** a ready source, **When** the user deletes it, **Then** retrieval visibility is
   removed first and the source, chunks, vectors, graph contribution, and derived metadata are
   deleted or report a verifiable incomplete state.

---

### User Story 2 - Retrieve evidence with hybrid and graph signals (Priority: P1)

A user asks a question over their private corpus. NRAG1 searches with semantic and keyword
signals, can add bounded query expansion, HyDE, and graph neighborhood evidence, then returns a
small diverse set of source-backed passages.

**Why this priority**: Demonstrating multiple retrieval strategies, and showing when each helps
or is bypassed, is the central learning goal of the POC.

**Independent Test**: Run a labeled query set with exact terms, paraphrases, multi-hop questions,
duplicates, and irrelevant sources; compare retrieval modes, provenance, diversity, permission
filters, and final source references.

**Acceptance Scenarios**:

1. **Given** an active user-owned corpus, **When** hybrid retrieval runs, **Then** dense and
   sparse candidates are fused into one deduplicated ranking under identical workspace filters.
2. **Given** a simple lookup query, **When** planning evaluates optional enhancements, **Then**
   HyDE and graph retrieval may be bypassed and the decision is recorded.
3. **Given** a complex or terminology-mismatched query, **When** HyDE or bounded query expansion
   is selected, **Then** generated query text contributes only an additional signal and never
   becomes evidence or a citation.
4. **Given** entities supported by the user's documents, **When** graph retrieval is selected,
   **Then** bounded paths resolve back to real, permitted source chunks before becoming
   candidates.
5. **Given** matching child chunks, **When** final context is assembled, **Then** bounded parent
   context, reranking, deduplication, and source diversity produce a compact evidence set with
   stable source locations.

---

### User Story 3 - Use a self-corrective grounded agent (Priority: P1)

The assistant follows a visible, bounded workflow: classify, optionally use memory, plan
retrieval, retrieve, grade evidence, generate an answer, grade groundedness, validate citations,
and either answer or abstain.

**Why this priority**: The POC must prove that advanced agentic behavior does not require
unbounded loops or unsupported answers.

**Independent Test**: Execute answerable, initially weak, unanswerable, invalid-citation, and
provider-failure fixtures; inspect routing, retry count, groundedness, citations, and terminal
outcome.

**Acceptance Scenarios**:

1. **Given** sufficient evidence, **When** generation completes, **Then** every material factual
   claim is linked to selected real source chunks.
2. **Given** weak evidence and remaining retry budget, **When** the document grade is
   insufficient, **Then** the system may rewrite the query and rerun retrieval no more than two
   times after the initial attempt.
3. **Given** the retry limit is exhausted or evidence remains weak, **When** the workflow
   terminates, **Then** it returns a clear insufficient-evidence response rather than a
   confident unsupported answer.
4. **Given** a candidate answer contains an unsupported claim or invalid citation, **When**
   groundedness and citation validation run, **Then** the claim is removed, regenerated once
   without new retrieval, or the workflow abstains.
5. **Given** a run completes or fails safely, **When** its trace is reviewed, **Then** node
   decisions, timing, retry count, retrieval signals, provider identity, and safe diagnostics
   are visible without raw secrets or unnecessary source content.

---

### User Story 4 - Use governed personal memory (Priority: P2)

The assistant keeps enough short-term conversation state to handle follow-up questions and can
store a small set of explicitly stable preferences or project context as long-term memory.

**Why this priority**: Memory demonstrates a distinct advanced capability, but must remain
personal, reviewable, and separate from enterprise-style document knowledge.

**Independent Test**: Start a follow-up conversation, opt in to a stable preference, retrieve it
later, review it, delete it, and verify that memory never appears as a document citation or in
another user's session.

**Acceptance Scenarios**:

1. **Given** an active conversation, **When** the next turn starts, **Then** bounded recent state
   and a current summary can be resumed without persisting every message as durable memory.
2. **Given** explicit user consent and an allowed stable preference, **When** long-term memory
   extraction is evaluated, **Then** a reviewable record and searchable representation may be
   created.
3. **Given** a new query, **When** personal memory is relevant, **Then** it is retrieved in a
   separate memory context and is never mixed with source chunks or citations.
4. **Given** the user reviews or deletes a memory, **When** the action completes, **Then**
   structured and searchable representations reflect the change and stale memory is unavailable.
5. **Given** memory has expired or consent is withdrawn, **When** a later workflow starts,
   **Then** the memory is excluded from agent context.

---

### User Story 5 - Operate NRAG1 safely through a complete frontend (Priority: P2)

An owner uses an authentication-aware responsive web interface to upload files, observe jobs,
inspect source citations, chat with the agent, review retrieval/agent traces, and manage memory.

**Why this priority**: The POC must be demonstrable end to end, not only through tests or
service calls.

**Independent Test**: Run the frontend from a clean setup, sign in, upload, ask a question, open
citation details, inspect job/trace states, and verify protected routing and safe error states.

**Acceptance Scenarios**:

1. **Given** an unauthenticated visitor, **When** a protected page is opened, **Then** the
   visitor is redirected to sign-in and no private content is rendered.
2. **Given** an authenticated owner, **When** a document is uploaded, **Then** the interface
   shows accepted, processing, ready, failed, retry, and delete states with meaningful errors.
3. **Given** an answer is returned, **When** the user opens a citation, **Then** the interface
   displays the real source reference and available page, slide, sheet, image, or timestamp
   location.
4. **Given** a failed, degraded, or uncertain run, **When** the interface renders it, **Then** it
   shows actionable status without presenting unsupported content as authoritative.
5. **Given** a user manages memory, **When** review or delete is requested, **Then** the UI
   requires authentication and reflects completion only after the underlying operation succeeds.

### Edge Cases

- A file is unsupported, corrupted, password-protected, empty, oversized, or has a misleading
  extension or content type.
- OCR, visual description, transcription, embedding, graph extraction, reranking, or a model
  provider is unavailable.
- Ingestion is retried or deleted while a job is running.
- A source has no useful extractable text, a graph has no entities, or a query returns no
  candidates.
- HyDE or expanded-query text is plausible but unsupported.
- Graph retrieval finds a fact without an active supporting source chunk.
- The same source is returned by dense, sparse, HyDE, and graph signals.
- The agent reaches two retrieval retries without stronger evidence.
- A generated citation points to a deleted, stale, unauthorized, or nonexistent chunk.
- Memory consent is withdrawn while an agent run is active.
- The user clears browser state, restarts the application, or resumes a prior conversation.
- A user or process attempts to access another user's workspace by changing an identifier.

## Requirements *(mandatory)*

### Functional Requirements

### Workspace and security

- **FR-001**: NRAG1 MUST support a personal workspace owner authenticated through protected
  credentials; passwords or credential equivalents MUST not be stored in plaintext.
- **FR-002**: Every document, job, chunk, graph fact, memory, conversation, and trace MUST be
  scoped to one workspace owner.
- **FR-003**: The system MUST not trust a browser-supplied owner or workspace identifier as
  the authorization source.
- **FR-004**: Secrets and provider credentials MUST be supplied through local environment or
  configuration and MUST not be committed.
- **FR-005**: Upload validation MUST enforce supported file family, extension/type agreement,
  content checks, and a POC-safe size limit.
- **FR-006**: User-visible errors MUST be safe and sensitive actions, including upload,
  deletion, authentication, and memory changes, MUST be auditable.

### Ingestion and knowledge preparation

- **FR-007**: The POC MUST support text/PDF, office documents, structured tabular files,
  images/scanned pages, and short audio/video samples.
- **FR-008**: The original source MUST be retained durably during processing, and its digest,
  type, owner, source identifier, and pipeline version MUST be recorded.
- **FR-009**: Ingestion MUST parse structure before semantic chunking and preserve available
  headings, paragraphs, lists, tables, page, slide, sheet, bounding-box, image, and timestamp
  locations.
- **FR-010**: OCR, visual description, and transcription MUST be represented as independently
  replaceable processing capabilities and record provider/version provenance.
- **FR-011**: Child chunks MUST remain linked to bounded parent context and stable source
  references.
- **FR-012**: Tables, code-like blocks, and short structured units MUST not be split arbitrarily.
- **FR-013**: Ingestion MUST be asynchronous, idempotent, retryable, observable by stage, and
  versioned.
- **FR-014**: No document or chunk MUST become retrieval-visible until the required indexing
  stages succeed and publish as one complete version.

### Hybrid, graph, and agent retrieval

- **FR-015**: Retrieval MUST support dense semantic search, sparse keyword search, and
  reciprocal-rank fusion under identical ownership filters.
- **FR-016**: Query expansion and HyDE MUST be bounded, configurable, and usable as additional
  signals without becoming evidence or citations.
- **FR-017**: The original question MUST participate in every retrieval plan.
- **FR-018**: Candidates MUST be deduplicated by stable chunk/document identity and diversified
  across available sources.
- **FR-019**: Child matches MUST expand to authorized bounded parent context before final
  reranking.
- **FR-020**: A configurable reranker MUST produce the final bounded candidate order.
- **FR-021**: Extracted graph entities and relationship assertions MUST retain supporting
  source-chunk provenance and MUST not be treated as unconditional truth.
- **FR-022**: Graph traversal MUST be bounded by depth and result count, use allow-listed
  parameterized operations, and never execute model-generated query text.
- **FR-023**: Graph facts MUST resolve back to active owner-authorized source chunks before
  becoming retrieval candidates.
- **FR-024**: Graph and non-graph candidates MUST enter the same fusion, deduplication,
  reranking, and citation-validation path.
- **FR-025**: The agent workflow MUST use an explicit typed state and conditional stages for
  classification, memory, planning, retrieval, grading, generation, groundedness, and
  citation validation.
- **FR-026**: Retrieval refinement MUST stop after two retries beyond the initial attempt.
- **FR-027**: The agent MUST keep the original question throughout and MUST prevent no-op
  rewrites or infinite routing loops.
- **FR-028**: Every answer claim requiring evidence MUST be supported by selected source
  context and a citation resolving to a real source chunk.
- **FR-029**: Failed groundedness or citation validation MUST allow no more than one answer-only
  regeneration before a safe insufficient-evidence result.
- **FR-030**: An answer MUST clearly abstain when evidence is missing, weak, contradictory, or
  unauthorized.

### Memory and lifecycle

- **FR-031**: Short-term conversation state MUST be resumable and bounded, without making every
  message durable long-term memory.
- **FR-032**: Long-term memory MUST be limited to user-approved stable preferences or project
  context, with owner scope, source, creation/update time, consent, status, and expiration.
- **FR-033**: Relevant long-term memory MUST be retrieved separately from document evidence and
  MUST never be used as a document citation.
- **FR-034**: Users MUST be able to review, correct, revoke, and delete personal memory.
- **FR-035**: Source deletion MUST cover original files, chunks, searchable representations,
  graph contributions, memory-derived artifacts governed by the source, and metadata.
- **FR-036**: Reprocessing MUST preserve the prior published version until the new version
  completes, then update visibility atomically.

### Observability, evaluation, and frontend

- **FR-037**: The system MUST record ingestion stage, retrieval strategy, graph use, HyDE use,
  reranking, agent node decisions, retry count, latency, provider identity, and safe errors.
- **FR-038**: Logs and traces MUST exclude secrets, raw credentials, unnecessary source content,
  raw hypothetical text, and full memory content.
- **FR-039**: The POC MUST maintain a small versioned evaluation dataset for ingestion,
  retrieval, graph, groundedness, citations, memory, and isolation.
- **FR-040**: The browser experience MUST provide authentication-aware routes, upload progress,
  job states, chat, citations, trace summaries, source deletion, and memory review/deletion.
- **FR-041**: The browser MUST remain typed and accessible at a POC-appropriate level, showing
  loading, empty, error, and insufficient-evidence states.
- **FR-042**: The POC MUST provide reproducible local setup with safe configuration examples and
  startup, migration, testing, shutdown, and reset instructions.

### Key Entities *(include if feature involves data)*

- **Workspace Owner**: The single trusted user identity and authorization boundary for POC data.
- **Document Source**: Original uploaded file with owner, digest, type, size, source identity,
  pipeline version, lifecycle, and deletion state.
- **Ingestion Job**: Asynchronous versioned stage status, attempts, safe errors, and publication.
- **Parent Chunk / Child Chunk**: Structured section-level context and independently
  searchable source-backed passage with location and provenance.
- **Search Candidate**: A ranked chunk from dense, sparse, HyDE, expanded-query, or graph
  retrieval before final selection.
- **Graph Contribution**: Source-supported entities and relationship assertions attributable
  to an active document publication.
- **Evidence Set**: Compact authorized source chunks selected for answer generation and
  citation.
- **Agent Run**: Typed original question, plan, memory context, candidates, retries, grades,
  answer, citations, trace, and terminal status.
- **Conversation State / Summary**: Bounded short-term state and source-range summary for one
  owner's conversation.
- **Memory Record**: An approved stable preference or project-context item, separate from
  document evidence, with consent, source, expiry, and lifecycle.
- **Trace / Evaluation Record**: Safe operational decisions and versioned quality/security
  measurements.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A clean local setup reaches the authenticated home page within 30 minutes using
  only the documented instructions.
- **SC-002**: 100% of tested cross-owner access attempts are denied with no content or metadata
  disclosure.
- **SC-003**: One representative fixture from each supported modality publishes successfully,
  and 100% of unsupported or invalid fixtures are rejected before indexing.
- **SC-004**: 100% of incomplete or failed ingestion runs remain absent from retrieval.
- **SC-005**: 100% of published child chunks retain stable source, parent, permission, and
  available location references.
- **SC-006**: On the versioned POC dataset, hybrid retrieval improves final recall by at least
  10% over either dense-only or sparse-only retrieval.
- **SC-007**: On the multi-hop subset, enabling graph retrieval improves final evidence recall
  by at least 10% without reducing owner-isolation correctness.
- **SC-008**: 100% of generated HyDE or query-expansion text is absent from evidence and
  citation outputs.
- **SC-009**: 100% of final graph-derived evidence paths resolve to at least one active
  supporting source chunk.
- **SC-010**: 100% of test runs with weak evidence terminate after at most two retrieval
  refinements and never enter an infinite loop.
- **SC-011**: 100% of returned citations resolve to active, owner-authorized source chunks, and
  all material factual claims in the validation corpus map to cited evidence.
- **SC-012**: 100% of insufficient-evidence fixtures abstain instead of returning a confident
  unsupported answer.
- **SC-013**: 100% of memory results remain separate from document evidence and citations.
- **SC-014**: 100% of tested source and memory deletions either complete across all registered
  representations or expose an incomplete workflow state.
- **SC-015**: A user can upload a normal POC file, start a question, and reach the answer or
  insufficient-evidence state in no more than four primary navigation steps.
- **SC-016**: A standard POC demonstration completes the full flow—upload, inspect job, ask,
  review citations, inspect trace, and delete—in under 30 minutes.

## Assumptions

- NRAG1 is a personal or local demonstration project for one primary owner, not a production
  multi-tenant SaaS.
- A small team or second local user may be used only to verify owner isolation; full tenant
  administration, organizations, and enterprise RBAC are out of scope.
- The POC intentionally demonstrates all advanced RAG subsystems, but limits concurrency, file
  size, corpus volume, traversal depth, model choice, and service replicas.
- A single implementation path may back multiple capability interfaces; provider adapters
  remain replaceable for OCR, vision, transcription, embedding, reranking, generation, and
  graph extraction.
- Production-only concerns such as high availability, autoscaling, enterprise SSO, legal hold,
  disaster recovery, and guaranteed global delivery are out of scope.
- Basic security means protected credentials, owner isolation, parameterized data access, file
  validation, safe secrets, bounded queries, no arbitrary model-generated code/query execution,
  audit events, and complete deletion workflows.
- Short-term memory is bounded and ordinary messages do not become long-term memory by default.
- The detailed technology stack, provider selections, local resource limits, and exact graph,
  retrieval, and agent tuning values are deferred to `/speckit-plan`.
