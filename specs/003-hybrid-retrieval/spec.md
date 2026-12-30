# Feature Specification: Advanced Hybrid Retrieval

**Feature Branch**: `003-hybrid-retrieval`

**Created**: 2026-12-28

**Status**: Draft

**Input**: User description: "Build permission-safe hybrid retrieval that combines semantic and
keyword signals, optional query enrichment, parent context, reranking, diversity controls, and
source-level provenance."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Retrieve authorized relevant evidence (Priority: P1)

An authenticated tenant user submits a question and receives a compact set of relevant source
passages from documents the user is permitted to access. The system combines meaning-based and
keyword-based search rather than relying on one signal.

**Why this priority**: Permission-safe, high-quality evidence retrieval is the foundation for
every downstream question-answering workflow.

**Independent Test**: Search a labeled evaluation corpus containing exact terms, paraphrases,
and cross-tenant documents, then verify relevance, permission filtering, stable fusion, and
provenance.

**Acceptance Scenarios**:

1. **Given** an authorized user and a query containing exact enterprise terminology, **When**
   retrieval runs, **Then** keyword-relevant passages are considered even if their semantic
   ranking is lower.
2. **Given** the same query expressed as a paraphrase, **When** retrieval runs, **Then**
   meaning-relevant passages are considered even if they use different terms.
3. **Given** equivalent dense and sparse rankings, **When** the results are fused, **Then** the
   same query and configuration produce the same ranked candidate set.
4. **Given** a relevant document owned by another tenant, **When** retrieval runs for the
   current tenant, **Then** that document is excluded before candidate fusion and no metadata
   or content is disclosed.
5. **Given** a document within the tenant that the user is not allowed to read, **When**
   retrieval runs, **Then** it is excluded by the same permission filter across all retrieval
   signals.

---

### User Story 2 - Expand difficult queries safely (Priority: P1)

For complex or terminology-mismatched questions, the system may generate additional query
signals, including a hypothetical answer passage. These signals improve candidate recall while
remaining aids to retrieval rather than evidence.

**Why this priority**: Query enrichment can recover relevant passages that direct query signals
miss, but it creates a risk of fabricated or misleading evidence if not isolated.

**Independent Test**: Compare retrieval with query expansion and HyDE enabled, disabled, and
bypassed, then verify that original-query results remain present, generated text is never
returned as evidence, and strategy use is recorded.

**Acceptance Scenarios**:

1. **Given** a complex query, **When** hypothetical-document retrieval is enabled and selected,
   **Then** a generated passage is embedded and used only as an additional search signal.
2. **Given** HyDE is used, **When** candidates are returned, **Then** the original user query
   still participates in retrieval and the hypothetical passage is absent from evidence
   outputs and citations.
3. **Given** a simple lookup query, **When** HyDE bypass criteria apply, **Then** no hypothetical
   passage is generated and diagnostics record that it was bypassed.
4. **Given** configured multi-query expansion, **When** variants are useful, **Then** the
   variants are limited, permission-filtered, deduplicated, and recorded as diagnostics.
5. **Given** query enrichment fails or times out, **When** the retrieval flow continues,
   **Then** it falls back to original-query retrieval with a non-sensitive diagnostic rather
   than returning generated content as evidence.

---

### User Story 3 - Produce context-rich, diverse passages (Priority: P1)

The system retrieves precise child passages, expands them with parent section context, removes
duplicate or near-duplicate material, and limits overrepresentation by any single document or
source.

**Why this priority**: Compact context must be both sufficiently complete and diverse enough
to support grounded downstream use without wasting context capacity.

**Independent Test**: Use fixtures containing repeated passages, overlapping chunks, multiple
documents, and long parent sections; verify parent expansion, deduplication, diversity, and
bounded result size.

**Acceptance Scenarios**:

1. **Given** a child passage that matches the query, **When** final context is assembled,
   **Then** its parent section is included or linked according to configured expansion limits.
2. **Given** the same content retrieved through multiple queries, signals, or chunks, **When**
   candidates are combined, **Then** stable document and chunk identities prevent duplicate
   passages in the final set.
3. **Given** many relevant chunks from one document and useful chunks from other sources,
   **When** diversity controls apply, **Then** the final set does not exceed the configured
   per-document concentration without discarding stronger evidence unnecessarily.
4. **Given** a result set approaching the configured context limit, **When** selection occurs,
   **Then** high-ranked passages and required provenance are retained within the limit.

---

### User Story 4 - Rerank and explain retrieval (Priority: P2)

The system evaluates the fused candidate set with a relevance model that considers the query
and passage together, then returns the highest-quality, grounded candidates with diagnostics
describing how they were selected.

**Why this priority**: Reranking improves final precision after high-recall candidate search,
and diagnostics support evaluation, support, and future tuning.

**Independent Test**: Run a labeled query set with known relevant passages and inspect final
rankings, per-stage counts, model identities, filters, scores, and provenance.

**Acceptance Scenarios**:

1. **Given** a fused candidate set, **When** reranking runs, **Then** each final candidate has a
   query-to-passage relevance assessment and the final order reflects those assessments.
2. **Given** reranking is unavailable or exceeds its safe processing limit, **When** retrieval
   completes, **Then** the system uses the last safe ranking, records degraded mode, and does
   not disclose an internal exception.
3. **Given** a completed retrieval, **When** diagnostics are inspected by an authorized user,
   **Then** they identify stages used, candidate counts, filters, HyDE/query-expansion use,
   provider/model versions, durations, and safe rejection counts.
4. **Given** a returned passage, **When** its provenance is inspected, **Then** its document,
   stable chunk, parent, source location, publication version, and permission scope are
   present.

---

### User Story 5 - Tune retrieval without weakening security (Priority: P2)

An administrator can enable or disable retrieval enhancements, adjust candidate and context
limits, and compare configurations against a versioned evaluation dataset without altering the
tenant permission boundary.

**Why this priority**: Retrieval quality requires controlled experimentation, while security
filters must remain invariant under every configuration.

**Independent Test**: Evaluate the same corpus under multiple configurations, including every
HyDE and query-expansion setting, and verify measurable quality differences with identical
authorization outcomes.

**Acceptance Scenarios**:

1. **Given** an authorized administrator changes a retrieval configuration, **When** the
   configuration is versioned and used, **Then** subsequent diagnostics identify that version.
2. **Given** HyDE, expansion, or reranking is disabled, **When** retrieval runs, **Then** the
   remaining stages execute without invalid references to disabled stages.
3. **Given** any valid configuration combination, **When** unauthorized documents are present in
   the evaluation corpus, **Then** permission filtering remains identical and no unauthorized
   candidate reaches fusion or output.

### Edge Cases

- A query is empty, extremely short, multilingual, ambiguous, or exceeds a safe input limit.
- Exact keyword matching and meaning-based matching rank entirely different relevant items.
- HyDE generates an irrelevant or speculative passage.
- Query expansion creates many duplicates or drifts away from the original intent.
- The dense, sparse, embedding, expansion, or reranking capability is temporarily unavailable.
- Permission or tenant metadata is missing from one index entry.
- A chunk references a parent that was deleted, superseded, or no longer belongs to the same
  publication.
- Multiple child chunks from one parent or multiple parents from one document dominate results.
- A result appears with the same stable identity but conflicting content or versions.
- Parent expansion pushes the selected context beyond the configured total limit.
- A candidate is authorized at retrieval time but permissions change before delivery.
- A score tie occurs across dense, sparse, fused, or reranked results.
- A document is reprocessed and old and new publication candidates are both encountered.
- Diagnostics contain sensitive content, generated passages, or provider errors.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Retrieval MUST accept a user query and trusted authenticated tenant and document
  permission context.
- **FR-002**: Every retrieval strategy MUST apply the same tenant and document permission
  filters before candidates can enter fusion or diagnostics.
- **FR-003**: Missing, stale, conflicting, or unparsable permission metadata MUST fail closed
  and exclude the candidate.
- **FR-004**: The system MUST support dense semantic candidate search over published child
  chunks.
- **FR-005**: The system MUST support sparse keyword search with term relevance ranking over
  the same published corpus.
- **FR-006**: Dense and sparse searches MUST run with equivalent tenant, permission, metadata,
  publication, and active-document filters.
- **FR-007**: The system MUST combine dense, sparse, and configured additional query rankings
  using Reciprocal Rank Fusion.
- **FR-008**: The original user query MUST participate in every configured retrieval mode and
  MUST remain traceable in diagnostics without unnecessary logging of user content.
- **FR-009**: HyDE MUST be independently configurable and default to automatic selection with
  an explicit off mode and forced mode for evaluation.
- **FR-010**: When HyDE is selected, the system MUST generate a hypothetical answer or document
  passage, embed it, and use it as an additional retrieval signal.
- **FR-011**: A hypothetical passage MUST never be returned as evidence, cited as a source,
  or replace the original query.
- **FR-012**: HyDE usage, bypass reason, provider/version, duration, token usage, and failure
  state MUST be recorded when observable.
- **FR-013**: Simple queries MUST be able to bypass HyDE using documented, versioned rules.
- **FR-014**: Multi-query expansion MUST be configurable, bounded, and applied only when
  useful according to documented versioned criteria.
- **FR-015**: Expanded queries MUST be treated as additional retrieval signals and MUST not be
  returned as user evidence.
- **FR-016**: Query expansion and HyDE MUST use bounded retries, timeouts, and generation
  limits.
- **FR-017**: Failure or timeout of query enrichment MUST permit safe fallback to original
  query retrieval.
- **FR-018**: The system MUST preserve configured metadata filters for document type, source,
  date, lifecycle, publication, and other allow-listed fields across all candidate signals.
- **FR-019**: Candidate fusion MUST use stable chunk and document identities to detect
  duplicates.
- **FR-020**: Duplicate or near-duplicate passages MUST be consolidated before final selection,
  retaining the strongest safe source references and scores.
- **FR-021**: Retrieved child passages MUST be able to expand to their immediate parent section
  while remaining bounded by context and source limits.
- **FR-022**: Parent expansion MUST not substitute an unrelated, unauthorized, stale, or
  cross-publication parent for a child.
- **FR-023**: Final selection MUST apply source-diversity limits to avoid excessive
  concentration from one document, source, parent, or source type.
- **FR-024**: Diversity controls MUST preserve the highest-ranked evidence where possible and
  MUST be deterministic for equal-ranked candidates.
- **FR-025**: The system MUST rerank a bounded fused candidate set by query-to-passage relevance
  using a configurable cross-encoder capability.
- **FR-026**: Reranking MUST occur after permission filtering, fusion, deduplication, and
  authorized parent association.
- **FR-027**: Reranking failure or timeout MUST fall back to the last safe ranking and MUST be
  recorded as degraded mode.
- **FR-028**: Final retrieval MUST return a compact set bounded by configured count, token or
  character, and per-document limits.
- **FR-029**: Every final passage MUST include stable chunk, parent, document, source,
  publication, and available location references.
- **FR-030**: Final output MUST distinguish evidence text from generated query text and MUST
  contain citations only for evidence.
- **FR-031**: Diagnostics MUST record retrieval configuration version, stages used, candidate
  counts, filters, fused and reranked counts, HyDE and expansion use, provider/model
  identities, latency, retries, and safe errors.
- **FR-032**: Diagnostics MUST not include secrets, sensitive document content, raw hypothetical
  passages, or unnecessary user query text.
- **FR-033**: Retrieval MUST exclude superseded, failed, unpublished, deleted, or otherwise
  inactive document publications.
- **FR-034**: Final permission state MUST be revalidated before evidence is delivered if the
  retrieval operation spans authorization-sensitive asynchronous work.
- **FR-035**: Retrieval stages and provider adapters MUST be independently configurable and
  measurable.
- **FR-036**: The system MUST expose bounded retrieval configuration profiles for interactive,
  evaluation, and debugging use without permitting profiles to disable permission filtering.
- **FR-037**: The feature MUST include a versioned labeled evaluation corpus covering exact
  match, semantic paraphrase, query expansion, HyDE benefit, parent-child context, duplicate,
  diversity, multimodal location, tenant isolation, and permission cases.
- **FR-038**: Automated tests MUST verify that changing retrieval settings cannot widen tenant
  or document access.
- **FR-039**: Tenant-isolation, permission-filter, generated-evidence, and unpublished-content
  tests MUST block release.
- **FR-040**: Retrieval quality, latency, token usage, provider usage, and cost MUST be
  measurable for each enabled configuration.

### Key Entities *(include if feature involves data)*

- **Retrieval Request**: A query, trusted tenant/user permission context, allowed metadata
  filters, strategy profile, and bounded output limits.
- **Query Signal**: The original query, an expanded variant, or a hypothetical passage used as
  a ranked retrieval input.
- **Candidate Result**: A permission-validated child passage with retrieval source, stable
  identity, rank, score, publication, and provenance.
- **Fused Candidate**: A deduplicated candidate with combined reciprocal rank contributions
  and source-diversity attributes.
- **Parent Context**: The authorized section-level context associated with a candidate child.
- **Reranked Passage**: A candidate with final query-to-passage relevance assessment.
- **Evidence Set**: The compact, diverse final collection of grounded passages returned for
  downstream use.
- **Retrieval Diagnostic**: Stage, filter, count, timing, configuration, fallback, and provider
  metadata with sensitive content excluded.
- **Retrieval Configuration**: A versioned set of candidate limits, signal weights or rank
  constant, HyDE policy, expansion policy, parent expansion, diversity, and reranking rules.
- **Evaluation Query**: A versioned labeled query with expected evidence, tenant/permission
  scope, and quality annotations.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of automated cross-tenant and unauthorized-document retrieval cases are
  excluded with no content or metadata disclosure across every configuration.
- **SC-002**: 100% of HyDE-enabled responses contain no generated hypothetical passage in
  evidence text, citations, or source identifiers.
- **SC-003**: On the versioned retrieval evaluation set, hybrid retrieval improves recall at
  the final evidence cutoff by at least 10% relative to either dense-only or sparse-only
  retrieval without reducing permission correctness.
- **SC-004**: Reranking improves relevance in the top result by at least 10% relative to
  pre-rerank fusion on the labeled hard-query subset.
- **SC-005**: At least 95% of final child evidence includes valid parent, document, source,
  publication, and available location provenance.
- **SC-006**: 100% of duplicate fixture cases produce no repeated stable chunk identity in the
  final evidence set.
- **SC-007**: The final evidence set meets configured count and content limits in 100% of
  acceptance tests.
- **SC-008**: Diversity controls ensure no single document exceeds 50% of a final multi-source
  set when at least two qualifying documents are available, unless a single-source-only
  profile is explicitly used.
- **SC-009**: With HyDE and expansion disabled or failed, 100% of tested queries still complete
  through original-query retrieval.
- **SC-010**: At least 95% of interactive retrievals return their final evidence set within
  3 seconds under the documented standard workload.
- **SC-011**: 100% of diagnostics identify whether HyDE and query expansion were used, bypassed,
  or degraded, including the active configuration version.
- **SC-012**: 100% of superseded, failed, unpublished, deleted, or permission-stale fixture
  candidates are excluded from final evidence.
- **SC-013**: Retrieval quality, p50/p95 latency, token usage, and estimated cost can be
  compared for every evaluation configuration.

## Assumptions

- Feature 002 provides durable published child-chunk and parent metadata, source locations,
  active publication identifiers, embeddings, and document permission metadata.
- A sparse-search capability can be supplied over the published chunk corpus without changing
  the permission model.
- Generated hypothetical passages and expanded queries are allowed for retrieval signals;
  generation of final answers is outside this feature.
- Default simple-query detection uses versioned thresholds for length, ambiguity, exact-entity
  presence, and vocabulary; administrators may force on/off for evaluation.
- The default final evidence set contains no more than 12 passages and is additionally bounded
  by a centrally configured content limit.
- A final evidence set is source-diverse when at least three qualifying documents exist; the
  exact lower bound is configurable without disabling permission filters.
- Query and diagnostic retention follows platform privacy policy; raw sensitive query content
  and generated passages are excluded from routine telemetry.
- Retrieval orchestration, evaluation, and diagnostics are in scope; answer generation, graph
  traversal, conversational memory, and agent loops are out of scope.
