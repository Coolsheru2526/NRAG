# Feature Specification: Knowledge Graph and GraphRAG Retrieval

**Feature Branch**: `004-knowledge-graph`

**Created**: 2026-12-28

**Status**: Draft

**Input**: User description: "Build a provenance-aware knowledge graph that extracts and
resolves supported entities and relationships, maintains them with source changes, and
contributes bounded, permission-safe evidence to retrieval."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Build a source-backed knowledge graph (Priority: P1)

When an authorized tenant document is published, the platform identifies entities and
relationships in its chunks and adds only schema-valid, source-supported graph facts. Every
fact retains its tenant, document, publication, and source-chunk provenance.

**Why this priority**: A knowledge graph is trustworthy only when every extracted entity and
relationship can be traced to permitted source evidence.

**Independent Test**: Process labeled source chunks containing known entities, aliases,
relationships, and unsupported claims; verify valid extraction, schema rejection, provenance,
and isolation between tenants.

**Acceptance Scenarios**:

1. **Given** a published tenant chunk with identifiable entities and a supported relationship,
   **When** graph extraction runs, **Then** valid structured entities and the relationship are
   created with that chunk as evidence.
2. **Given** extraction output that violates the entity or relationship schema, **When**
   validation runs, **Then** invalid output is rejected and no unsupported graph fact is
   persisted.
3. **Given** the same fact is supported by multiple source chunks, **When** extraction completes,
   **Then** the graph retains distinct provenance references for each supporting chunk.
4. **Given** a chunk from Tenant B, **When** Tenant A's graph is inspected or updated, **Then**
   no Tenant B node, relationship, label, or source metadata is visible or mutable.

---

### User Story 2 - Resolve equivalent entities (Priority: P1)

The platform recognizes aliases and duplicate mentions that refer to the same real-world entity
without merging clearly distinct entities. Resolved identity retains evidence and can be
audited or corrected.

**Why this priority**: Duplicate nodes fragment graph context, while false merges can create
unsupported relationships and cross-document conclusions.

**Independent Test**: Run a corpus containing aliases, spelling variants, same-name distinct
entities, and conflicting identifiers, then verify merge, no-merge, provenance, and review
behavior.

**Acceptance Scenarios**:

1. **Given** strong matching identifiers or aliases for one entity, **When** resolution runs,
   **Then** equivalent mentions map to one canonical entity and retain their source references.
2. **Given** two same-name entities in different tenants, **When** resolution runs, **Then**
   they remain separate tenant-scoped entities.
3. **Given** same-name entities with conflicting or insufficient distinguishing attributes,
   **When** automatic resolution runs, **Then** the system does not merge them automatically
   and records a reviewable ambiguity.
4. **Given** a later correction changes a resolution decision, **When** the correction is
   applied, **Then** graph links and provenance are updated without inventing or deleting
   unrelated facts.

---

### User Story 3 - Keep graph state synchronized with document lifecycle (Priority: P1)

When a document is reprocessed or deleted, graph facts derived from that source are updated or
removed without affecting facts supported by other documents. Reprocessing does not expose a
partially updated graph.

**Why this priority**: Graph truth, provenance, and permissions become stale whenever their
source documents change, so lifecycle synchronization is a security and correctness
requirement.

**Independent Test**: Publish one source, reprocess it with changed entities and facts, fail a
reprocessing run, then delete the source; verify atomic replacement, rollback, and complete
removal behavior.

**Acceptance Scenarios**:

1. **Given** a new successful document publication, **When** graph reprocessing completes,
   **Then** the prior graph contribution from that document is replaced with the new supported
   contribution atomically.
2. **Given** a failed graph reprocessing run, **When** retrieval occurs, **Then** the prior
   completed graph contribution remains active and no partial replacement is visible.
3. **Given** a relationship supported by two documents, **When** one source is deleted,
   **Then** only the deleted source's provenance and unsupported contribution are removed.
4. **Given** a source graph contribution is no longer supported by any active document,
   **When** deletion completes, **Then** the unsupported relationship and orphaned graph data
   become unavailable.

---

### User Story 4 - Retrieve bounded graph evidence (Priority: P1)

An authenticated user asks a question. The platform identifies relevant starting entities from
the query or already authorized vector passages and traverses a bounded neighborhood to find
additional graph facts and their supporting source chunks.

**Why this priority**: Graph traversal complements text similarity with connected context,
but must remain bounded, permission-safe, and evidence-backed.

**Independent Test**: Query a graph fixture with known paths, inaccessible branches, cycles,
and missing support; verify seed resolution, bounded traversal, chunk recovery, permission
filtering, and traceability.

**Acceptance Scenarios**:

1. **Given** an entity explicitly named in a user query, **When** graph retrieval starts,
   **Then** matching authorized entities may seed traversal within the active tenant.
2. **Given** entities present in permission-filtered vector passages, **When** graph expansion
   runs, **Then** authorized graph neighborhoods may be retrieved from those entities.
3. **Given** a configured traversal depth and result limit, **When** a dense graph has many
   paths, **Then** expansion stops at those bounds and records truncation without timing out
   or leaking unrelated data.
4. **Given** a graph fact on a returned path, **When** supporting evidence is assembled,
   **Then** every relationship has at least one currently authorized source chunk.
5. **Given** no authorized supporting chunk exists, **When** graph retrieval evaluates a fact,
   **Then** the fact is excluded rather than returned as truth.

---

### User Story 5 - Merge graph and vector evidence safely (Priority: P2)

The retrieval pipeline combines graph-supported facts and source chunks with vector evidence
while preserving deduplication, source diversity, provenance, and permission controls.

**Why this priority**: Graph context has value only when it strengthens a compact evidence set
without displacing or bypassing source-grounded retrieval.

**Independent Test**: Run labeled queries where graph evidence adds unique context, duplicates
vector passages, crosses dense paths, or has no permitted source; inspect the merged final
evidence and diagnostics.

**Acceptance Scenarios**:

1. **Given** unique graph-supported source chunks, **When** evidence is merged with vector
   results, **Then** those chunks enter the common ranking and selection flow as graph candidates.
2. **Given** the same source chunk found through graph and vector signals, **When** results are
   merged, **Then** it appears once with combined provenance.
3. **Given** graph evidence without an authorized supporting chunk, **When** final evidence is
   assembled, **Then** the fact and path are excluded.
4. **Given** a completed graph retrieval, **When** diagnostics are inspected, **Then** seed
   entities, bounded path counts, filtered/truncated counts, supporting chunk IDs, timing, and
   failure mode are visible without sensitive raw content.

### Edge Cases

- Extracted output is malformed, contains unknown entity types, or omits supporting chunk
  references.
- The same name refers to multiple entities in one tenant or includes aliases in multiple
  languages.
- A proposed merge would connect facts from mutually incompatible entity attributes.
- A relationship is asserted by one source and contradicted by another.
- A node has no active supporting chunks after reprocessing or deletion.
- Reprocessing and deletion of the same document occur concurrently.
- Graph retrieval starts from an unrecognized entity or a vector passage with no graph link.
- A traversal encounters cycles, highly connected nodes, or many paths to the same fact.
- A path crosses a tenant boundary or includes a relationship supported only by an
  unauthorized document.
- Permissions change after graph traversal begins but before supporting chunks are returned.
- Traversal reaches the depth or count limit while additional relevant paths remain.
- A generated graph statement attempts to select, write, or execute unrestricted operations.
- Graph and vector signals contain the same source chunk under different versions.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST process only published, tenant-authorized document chunks as
  graph extraction inputs.
- **FR-002**: The system MUST extract candidate entities and relationships through structured
  outputs validated against versioned schemas.
- **FR-003**: Invalid or incomplete structured extraction output MUST be rejected without
  persisting graph changes.
- **FR-004**: Every extracted entity and relationship MUST include at least one tenant,
  document, publication, and source-chunk provenance reference.
- **FR-005**: The system MUST represent extracted relationships as assertions with evidence,
  not as automatically true or universal facts.
- **FR-006**: Relationship assertions MUST retain subject, relationship type, object,
  confidence or review metadata, and evidence references.
- **FR-007**: Graph storage MUST prevent cross-tenant entity or relationship resolution and
  access.
- **FR-008**: Equivalent entities MUST be resolved within the same tenant using deterministic
  identifiers, normalized aliases, and configured similarity evidence.
- **FR-009**: Entity resolution MUST not automatically merge candidates when distinguishing
  identifiers, attributes, or provenance conflict.
- **FR-010**: Ambiguous resolution decisions MUST be recorded for review and MUST not silently
  create cross-entity relationships.
- **FR-011**: Each canonical entity MUST retain links to aliases, source mentions, and
  supporting chunks.
- **FR-012**: Graph nodes and edges MUST be linked to source chunks and publication versions.
- **FR-013**: Repeated processing of the same chunk and graph version MUST not create duplicate
  nodes, aliases, relationships, or provenance links.
- **FR-014**: A document publication MUST produce a new isolated graph contribution version
  before replacing the prior active contribution.
- **FR-015**: Graph contribution publication MUST be atomic from retrieval's perspective.
- **FR-016**: Failed reprocessing MUST leave the prior active graph contribution and its
  provenance available.
- **FR-017**: A successful reprocessing update MUST deactivate prior facts attributable only
  to the replaced source version.
- **FR-018**: Document deletion MUST immediately disable graph evidence for the source, then
  remove unreferenced facts and provenance through an idempotent workflow.
- **FR-019**: A graph node or relationship MUST remain available only while at least one
  active, permitted source supports it.
- **FR-020**: Graph retrieval MUST accept trusted tenant and document permission context and
  MUST never trust a caller-supplied tenant override.
- **FR-021**: Graph seed entities MAY be derived from the user query or from already
  permission-filtered vector-retrieved passages.
- **FR-022**: Seed matching and entity expansion MUST be limited to the active tenant and
  allowed document/publication scope.
- **FR-023**: Graph neighborhoods MUST use a configured maximum traversal depth.
- **FR-024**: Graph retrieval MUST enforce configured maximum path, node, relationship,
  support-chunk, and final-result counts.
- **FR-025**: Graph traversal MUST terminate on configured bounds and record bounded
  truncation.
- **FR-026**: Every returned graph path and relationship MUST be supported by one or more
  currently authorized source chunks.
- **FR-027**: Graph facts lacking an active authorized supporting chunk MUST be excluded from
  retrieval.
- **FR-028**: The system MUST retrieve and return supporting source chunks for graph facts
  rather than returning relationship text as unsupported evidence.
- **FR-029**: Permission checks MUST apply at seed matching, traversal, relationship exposure,
  supporting-chunk lookup, and final graph evidence delivery.
- **FR-030**: Graph retrieval MUST not execute arbitrary generated graph-query text.
- **FR-031**: Graph data access MUST use only parameterized, versioned, allow-listed query
  templates with validated inputs.
- **FR-032**: Graph evidence MUST be emitted as a ranked candidate signal compatible with the
  common retrieval fusion and deduplication flow.
- **FR-033**: Graph and vector candidates with the same stable source chunk MUST be merged,
  retaining both provenance paths.
- **FR-034**: Graph path information MUST not replace source content as evidence or citation.
- **FR-035**: Graph traversal diagnostics MUST record seed count, traversal depth, node/path/
  relationship counts, filtered counts, truncation, support-chunk counts, timing, and safe
  errors.
- **FR-036**: Diagnostics MUST not include unrestricted graph dumps, sensitive source content,
  arbitrary generated query text, or secrets.
- **FR-037**: The system MUST record extraction, resolution, traversal, deletion, and model or
  schema version metadata.
- **FR-038**: Graph operations MUST be audited when they change canonical entities, merge
  identities, reprocess contributions, or delete graph data.
- **FR-039**: The feature MUST include tests for schema validation, resolution, lifecycle
  replacement, deletion, bounded traversal, supporting evidence, permission filtering, query
  allow-listing, and graph/vector merge behavior.
- **FR-040**: Cross-tenant graph leakage, unsupported fact exposure, arbitrary-query execution,
  and incomplete deletion failures MUST block release.

### Key Entities *(include if feature involves data)*

- **Entity Mention**: A structured candidate extracted from one source chunk, including label,
  type, aliases, attributes, confidence, and provenance.
- **Canonical Entity**: The tenant-scoped resolved identity that groups supported equivalent
  mentions.
- **Resolution Decision**: A merge, no-merge, or ambiguous result with evidence, model/rule
  version, and auditability.
- **Relationship Assertion**: A subject-relation-object assertion supported by one or more
  source chunks; it is evidence-bearing, not unconditional truth.
- **Graph Contribution**: The isolated graph changes attributable to one document publication
  and graph-processing version.
- **Source Support**: The required link from an entity or relationship assertion to an active
  tenant document publication and source chunk.
- **Traversal Seed**: An authorized entity identified from a query or vector evidence.
- **Graph Path**: A bounded sequence of entities and relationship assertions within permission
  scope.
- **Graph Candidate**: A ranked source chunk retrieved through graph paths, with path and
  support provenance for common retrieval fusion.
- **Graph Traversal Trace**: Safe counts, bounds, provider/version, filtering, timing, and
  truncation details for one retrieval.
- **Deletion Workflow**: The idempotent removal of document contributions, orphaned facts, and
  source links.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of automated cross-tenant graph seed, traversal, entity, relationship,
  supporting-chunk, update, and deletion cases are denied without disclosure or mutation.
- **SC-002**: 100% of returned graph-derived facts and paths have at least one active,
  authorized supporting source chunk.
- **SC-003**: 100% of schema-invalid extraction fixtures are rejected without graph changes.
- **SC-004**: Repeated processing of the same source and graph version produces zero duplicate
  canonical entities, relationships, aliases, or provenance links.
- **SC-005**: On the labeled identity corpus, at least 95% of true duplicate entities resolve
  correctly and no tested conflicting-identity pair is automatically merged.
- **SC-006**: 100% of failed reprocessing fixtures leave the previous active graph contribution
  visible and complete with no partial replacement.
- **SC-007**: 100% of deleted document fixtures become graph-invisible immediately and remove
  every unsupported graph contribution or report a verifiable incomplete state.
- **SC-008**: 100% of bounded-traversal fixtures stop within configured depth, path, node,
  relationship, and support-chunk limits.
- **SC-009**: Graph traversal adds at least 10% final evidence recall on the labeled
  multi-hop query subset compared with vector-only retrieval without reducing permission
  correctness.
- **SC-010**: At least 95% of graph/vector duplicate source chunks are merged into one final
  evidence item with both provenance paths.
- **SC-011**: 100% of graph candidates are compatible with the common retrieval evidence format
  and identify the supporting source as the citation target.
- **SC-012**: 100% of traversal diagnostics state whether bounds truncated results and identify
  safe counts and model/schema versions.
- **SC-013**: 95% of graph-enriched interactive retrievals complete within 4 seconds under the
  documented standard workload.

## Assumptions

- Feature 002 provides source chunks, stable source references, active publication state, and
  document lifecycle events.
- Feature 003 provides the common retrieval candidate, fusion, ranking, deduplication,
  evidence, and trace contracts.
- Entity and relationship schemas are versioned and initially cover enterprise people,
  organizations, products, projects, documents, locations, dates, concepts, events, and
  allow-listed typed relations.
- Entity types and relationship types outside the allow-list are rejected or retained as
  reviewable extraction candidates, not persisted as arbitrary graph schema.
- Automatic entity resolution requires conservative evidence; ambiguous or conflicting cases
  remain separate until reviewed.
- Source chunks, not graph edges or generated statements, are the authoritative evidence and
  citation targets.
- Traversal and result limits are centrally configurable; exact defaults are selected during
  planning and evaluated before production use.
- Graph extraction, update, deletion, retrieval, diagnostics, and source-supported fusion are
  in scope; answer generation, graph editing by end users, and unconstrained analytics are out
  of scope.
