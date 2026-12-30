# Feature Specification: Self-Corrective Agentic RAG

**Feature Branch**: `005-agentic-rag`

**Created**: 2026-12-28

**Status**: Draft

**Input**: User description: "Orchestrate a bounded, observable question-answering workflow that
uses authorized memory and retrieval, self-corrects insufficient evidence, and returns only
grounded answers with valid source citations."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Answer a question from grounded evidence (Priority: P1)

An authenticated tenant user asks a question. The system classifies the question, chooses
appropriate authorized context, retrieves evidence, grades it, and returns a direct answer
whose factual claims are supported by real source chunks and citations.

**Why this priority**: Grounded answers are the primary user value, and unsupported generation
would invalidate the safety and retrieval features beneath the workflow.

**Independent Test**: Run labeled questions with known answers and source chunks, then verify
classification, evidence selection, answer correctness, groundedness, citation resolution, and
tenant permission enforcement.

**Acceptance Scenarios**:

1. **Given** an authorized user asks a question answerable from tenant documents, **When** the
   workflow completes, **Then** the user receives a concise answer with citations to every
   evidence-supported factual claim requiring a source.
2. **Given** the same question can be answered without query enrichment, **When** planning
   selects a direct strategy, **Then** unnecessary rewrites, hypothetical documents, and graph
   retrieval are bypassed without losing the original question.
3. **Given** an evidence passage is relevant and authorized, **When** the answer is generated,
   **Then** the answer is limited to information supported by selected evidence or explicit
   non-factual framing.
4. **Given** a citation appears in the answer, **When** citation validation runs, **Then** it
   resolves to an existing, active, authorized source chunk included in the workflow context.

---

### User Story 2 - Use memory without widening knowledge access (Priority: P1)

The system retrieves short-term conversation context and appropriate long-term personal memory
for continuity, while enterprise evidence and permissions remain independently enforced.

**Why this priority**: Conversational continuity improves usability, but memory must not be
treated as enterprise evidence or used to bypass tenant and document authorization.

**Independent Test**: Ask follow-up questions with and without memory, including cross-tenant
and stale memory cases, then verify continuity, scope, evidence distinction, and no unauthorized
data disclosure.

**Acceptance Scenarios**:

1. **Given** the user refers to an earlier message in the same active conversation, **When**
   the workflow plans context, **Then** relevant short-term context is included without
   copying every prior message.
2. **Given** consented, retained user-scoped long-term memory is relevant, **When** memory
   retrieval runs, **Then** only active memory for that user and tenant is considered.
3. **Given** memory contains a factual-looking statement, **When** the workflow answers an
   enterprise question, **Then** memory is not accepted as the sole supporting citation for a
   document claim.
4. **Given** another user's or tenant's memory exists, **When** the current workflow retrieves
   memory, **Then** that memory is excluded and undisclosed.

---

### User Story 3 - Refine weak retrieval with bounded correction (Priority: P1)

When retrieved evidence is weak, the workflow may rewrite the query and retry a different
retrieval strategy. Correction is bounded to two retries initially and always preserves the
original question and attempts used for final provenance.

**Why this priority**: Automatic refinement improves recall for difficult questions, but
unbounded loops or query drift can create cost, latency, and grounding failures.

**Independent Test**: Use queries that fail initially and succeed after one or two refinements,
plus permanently unanswerable queries, then inspect retry counts, decisions, termination, and
final evidence.

**Acceptance Scenarios**:

1. **Given** relevance grading finds insufficient evidence, **When** the retry limit has not
   been reached, **Then** the query is rewritten or the plan is adjusted and retrieval runs
   again.
2. **Given** a run has completed two retrieval-refinement retries after the initial attempt,
   **When** evidence remains insufficient, **Then** the workflow terminates without a third
   retry and returns a clear insufficient-evidence response.
3. **Given** a rewritten query is used, **When** retrieval and diagnostics are recorded,
   **Then** both the original and rewritten questions remain available, with the original
   retained as the user's intent.
4. **Given** a retrieval stage repeatedly returns an error or no improvement, **When** retry
   conditions are evaluated, **Then** the workflow stops under configured error and loop
   guards rather than continuing indefinitely.

---

### User Story 4 - Validate groundedness and citations (Priority: P1)

Before delivery, the system grades whether the proposed answer is supported by selected
evidence and validates that all citations resolve to real authorized chunks. Unsupported claims
and invalid citations are corrected or the response is downgraded.

**Why this priority**: Retrieval success alone does not guarantee answer faithfulness; final
validation is the release boundary for user-visible claims.

**Independent Test**: Inject supported, partially supported, unsupported, fabricated-citation,
stale-citation, and unauthorized-source answer cases, then verify blocking or
insufficient-evidence outcomes.

**Acceptance Scenarios**:

1. **Given** all material claims in a candidate answer are supported, **When** groundedness and
   citation validation complete, **Then** the answer and validated citations are returned.
2. **Given** a candidate answer contains a claim not supported by selected evidence, **When**
   validation runs, **Then** the unsupported claim is not delivered as factual content.
3. **Given** a citation references nonexistent, superseded, unauthorized, or graph-only text,
   **When** validation runs, **Then** the citation is rejected and the answer is corrected or
   replaced with an insufficient-evidence response.
4. **Given** evidence remains weak or citation validation cannot establish support, **When**
   final decision occurs, **Then** the user receives a clear uncertainty response instead of
   a confident unsupported answer.

---

### User Story 5 - Diagnose and evaluate agent decisions (Priority: P2)

An operator or evaluator inspects node-level decisions, timings, retries, retrieval provenance,
model usage, and final outcome without exposing unnecessary user or document content.

**Why this priority**: Explicit workflow observability is necessary to diagnose loops, quality
regressions, cost, and grounding failures.

**Independent Test**: Run successful, retried, degraded, and insufficient-evidence workflows;
verify traces for every node and conditional transition while checking sensitive-data
redaction.

**Acceptance Scenarios**:

1. **Given** a completed workflow, **When** an authorized trace is inspected, **Then** it shows
   node order, transition decisions, timing, model/provider versions, retry count, and retrieval
   provenance.
2. **Given** a node failure or timeout, **When** the workflow reaches a safe terminal state,
   **Then** the trace records the degraded path and excludes secrets and unnecessary source
   content.
3. **Given** a versioned evaluation question, **When** the workflow runs, **Then** answer quality,
   groundedness, citation validity, latency, retries, token usage, and cost can be compared to
   prior versions.

### Edge Cases

- The user asks an empty, extremely long, ambiguous, multilingual, or non-retrieval question.
- Memory is absent, stale, revoked, or irrelevant to the current question.
- Retrieval returns no candidates, only unauthorized candidates, or only generated artifacts.
- Document relevance is borderline or contradictory across sources.
- Rewrites repeat the same query or drift from the original intent.
- The workflow reaches the two-retry limit with poor evidence.
- A provider times out during classification, HyDE, retrieval, answer generation, or grading.
- Reranking, graph retrieval, or memory is unavailable but core retrieval remains usable.
- The answer cites a valid chunk that does not actually support the associated claim.
- A cited source is deleted or permission-revoked after retrieval but before response.
- A generated answer includes unsupported numbers, dates, relationships, or extrapolations.
- A conditional transition produces an invalid or unknown state value.
- Concurrent duplicate requests create multiple identical workflow runs or memory effects.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The workflow MUST use an explicit typed state that identifies the original
  question, current query, tenant/user context, strategy, memory references, retrieval evidence,
  grades, retries, trace, and terminal outcome.
- **FR-002**: State transitions MUST be explicit and deterministically connected by conditional
  decisions.
- **FR-003**: The original user question MUST remain immutable and available throughout the
  workflow.
- **FR-004**: The workflow MUST classify the query's intent and whether retrieval, memory,
  query expansion, HyDE, graph retrieval, or a simple direct path is applicable.
- **FR-005**: Classification output MUST be validated against a bounded set of versioned
  outcomes.
- **FR-006**: The system MUST retrieve relevant short-term conversation memory only for the
  current authorized conversation.
- **FR-007**: The system MUST retrieve consented, active, user-and-tenant-scoped long-term
  memory only when selected by the memory decision.
- **FR-008**: Conversational memory MUST remain distinct from enterprise evidence and MUST not
  be used as a citation target for document facts.
- **FR-009**: A retrieval plan MUST identify enabled strategy, candidate limits, retry policy,
  query variants, and graph/HyDE use while preserving mandatory tenant and document filters.
- **FR-010**: Query rewriting or expansion MUST be bounded and MUST be treated as an optional
  retrieval aid, not as evidence.
- **FR-011**: HyDE MUST be optional and bypassable for simple queries, and hypothetical text
  MUST never appear as evidence or citations.
- **FR-012**: Dense and sparse retrieval MUST use the same trusted tenant, publication, and
  document permission context.
- **FR-013**: Graph retrieval MUST run only when selected and MUST return only
  permission-filtered source-chunk evidence from the graph retrieval feature.
- **FR-014**: Dense, sparse, HyDE, query-expansion, and graph candidates MUST be fused and
  deduplicated under stable source-chunk identity.
- **FR-015**: Retrieved child evidence MUST be able to expand to bounded, authorized parent
  context.
- **FR-016**: Candidate reranking MUST be performed under a configured bounded pool before
  relevance grading.
- **FR-017**: The workflow MUST grade retrieved documents for relevance to the original
  question and current retrieval intent.
- **FR-018**: Weak or insufficient evidence MUST trigger at most two retrieval-refinement
  retries beyond the initial retrieval attempt.
- **FR-019**: A retry MUST record the rewrite or strategy change, attempt number, evidence
  outcome, and reason.
- **FR-020**: Repeated no-op rewrites, invalid transitions, provider failures, or the retry
  limit MUST terminate refinement.
- **FR-021**: The workflow MUST have explicit loop and total-recursion limits that cannot be
  overridden by generated model output.
- **FR-022**: Answer generation MUST receive only selected authorized evidence, relevant memory,
  and safe instructions.
- **FR-023**: Every material factual claim produced by the model MUST be supported by selected
  evidence or omitted/qualified.
- **FR-024**: The answer MUST not present hypothetical passages, rewritten queries, graph
  relationship summaries, or memory as document evidence.
- **FR-025**: The workflow MUST grade answer groundedness against the exact selected evidence.
- **FR-026**: The workflow MUST validate every citation reference by resolving it to a real,
  active, authorized source chunk included in the run.
- **FR-027**: A citation MUST support its associated claim or be removed/rejected.
- **FR-028**: Invalid citations, unsupported claims, or failed grounding MUST cause correction
  within strict non-retrieval bounds or a terminal insufficient-evidence response.
- **FR-029**: The system MUST return a clear uncertainty or insufficient-evidence response when
  support is weak, conflicting beyond resolution, or unavailable.
- **FR-030**: An insufficient-evidence response MUST not contain a confident unsupported
  answer or fabricated citation.
- **FR-031**: The workflow MUST revalidate document permissions before final answer delivery if
  authorization-sensitive work is asynchronous.
- **FR-032**: Node execution MUST record start/end timing, decision, model/provider version,
  retry count, safe failure, token usage, and retrieval provenance.
- **FR-033**: Traces MUST not log secrets, raw memory, unnecessary user/document content,
  hypothetical documents, or provider exception bodies.
- **FR-034**: The workflow MUST include a versioned, labeled evaluation corpus for intent
  classification, retrieval planning, retries, groundedness, citation validity, uncertainty,
  memory scope, tenant isolation, and loop prevention.
- **FR-035**: Tests MUST cover each node, every conditional transition, successful and failed
  providers, two-retry termination, groundedness, citation resolution, memory authorization,
  and no-evidence behavior.
- **FR-036**: Tenant leakage, unsupported factual claims, invalid citations, and infinite-loop
  failures MUST block release.

### Key Entities *(include if feature involves data)*

- **Agent Run**: One user question and tenant/user context processed through a versioned
  workflow to a terminal answer or insufficient-evidence outcome.
- **Typed Agent State**: The explicit immutable and mutable values available to every node,
  including original question, current query, plan, evidence, grades, retries, and trace.
- **Query Classification**: The validated intent and selected capability decisions for one run.
- **Retrieval Plan**: The configured combination of memory, dense, sparse, HyDE, expansion,
  graph, parent expansion, reranking, and limits.
- **Memory Context**: Authorized short-term and eligible long-term memory references, separated
  from evidence.
- **Evidence Set**: Authorized, deduplicated, reranked source chunks with provenance and
  relevance grades.
- **Grounded Answer Candidate**: A proposed answer with claim-to-evidence and citation mapping.
- **Groundedness Grade**: A validated result describing supported and unsupported answer claims.
- **Citation Validation**: Resolution and support checks for every user-visible citation.
- **Agent Trace**: Safe node-level timing, decisions, retries, provider identity, and retrieval
  provenance.
- **Insufficient-Evidence Response**: A terminal response that states what cannot be answered
  safely and may identify the missing support without hallucinating.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of automated cross-tenant and unauthorized-document or memory cases are
  excluded from evidence, answer generation, citations, and diagnostics.
- **SC-002**: 100% of returned citations resolve to active, authorized source chunks included
  in the workflow's selected evidence.
- **SC-003**: 100% of material factual claims in validated answers map to at least one cited
  supporting source in the claim-level evaluation corpus.
- **SC-004**: 100% of generated hypothetical passages and rewritten/expanded query texts are
  absent from citations and final source-evidence sections.
- **SC-005**: 100% of low-evidence, unanswerable, and exhausted-retry fixtures terminate with
  an insufficient-evidence response rather than a confident unsupported answer.
- **SC-006**: No workflow test exceeds two retrieval-refinement retries after the initial
  retrieval attempt, and 100% of loop fixtures terminate within configured node/recursion bounds.
- **SC-007**: At least 90% of labeled answerable evaluation questions receive a grounded,
  citation-valid answer on the versioned corpus.
- **SC-008**: At least 95% of claims labeled supported remain correct after answer validation,
  measured against the evaluation dataset.
- **SC-009**: At least 95% of completed runs contain a trace for every executed node and every
  conditional transition without sensitive-content violations.
- **SC-010**: 95% of interactive answerable queries complete within 8 seconds under the
  documented standard workload and provider configuration.
- **SC-011**: Evaluation reports show answer quality, groundedness, citation validity, latency,
  retries, token usage, and estimated cost by workflow version.
- **SC-012**: 100% of duplicate or replayed workflow requests use the configured idempotency
  identity without creating duplicate user-visible answers or memory writes.

## Assumptions

- Features 001-004 provide authenticated tenant context, governed memory interfaces, multimodal
  published chunks, hybrid retrieval, graph candidates, parent provenance, and valid citation
  source references.
- The system does not persist every message as long-term memory; long-term memory behavior is
  separately governed and only eligible memory is requested.
- Initial answer generation is source-grounded and does not use arbitrary tools, code
  execution, database queries, or unconstrained external actions.
- Two retrieval-refinement retries is an initial experimental maximum and is configurable only
  downward or through a future reviewed specification change.
- Insufficient-evidence responses may state that the available sources do not support an answer
  and may suggest authorized next steps without inventing facts.
- The original question, safe trace metadata, and final outcome are retained according to
  platform privacy policy; routine traces exclude unnecessary raw prompt and source content.
- Final answer generation, grounding, citation validation, and traces are in scope; autonomous
  tool execution and long-running external actions are out of scope.
