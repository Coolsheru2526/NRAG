# Implementation Plan: Knowledge Graph and GraphRAG Retrieval

**Branch**: `004-knowledge-graph` | **Date**: 2026-12-28 | **Spec**: [spec.md](./spec.md)

## Summary

Add a provenance-aware knowledge graph to NEXUS RAG using Neo4j and the official
Neo4j/LangChain integration where graph-building and retrieval adapters benefit from it.
Published source chunks are converted into schema-validated entity mentions and relationship
assertions, resolved conservatively within tenant scope, and written as isolated document
contributions. Every node and relationship remains linked to active tenant/document/publication
and source-chunk evidence.

Graph retrieval identifies authorized seeds from user-query entity recognition or permission-
filtered vector passages, executes bounded allowlisted Cypher templates, resolves every path
back to authorized source chunks, and emits a ranked candidate signal for Feature 003 fusion.
Graph text is never authoritative evidence or a citation by itself; source chunks remain the
only evidence target.

## Technical Context

**Language/Version**: Python 3.12+

**Primary Dependencies**: Neo4j Python driver, Neo4j schema/query tooling, official
Neo4j/LangChain graph integration where appropriate, configurable extraction model behind a
Pydantic boundary, FastAPI, SQLAlchemy/PostgreSQL for lifecycle metadata, Celery/Redis for
asynchronous graph contribution builds, Feature 002 chunk/provenance contracts, Feature 003
retrieval candidate/fusion contracts, pytest

**Storage**: Neo4j for tenant-scoped entity/relationship/contribution graph; PostgreSQL for
graph run/version/deletion metadata, audit, extraction review, and active contribution pointer;
source content remains in Feature 002 stores and is referenced rather than duplicated

**Testing**: pytest; Neo4j integration container; Pydantic schema fixtures; Cypher allowlist
and injection tests; tenant isolation/security tests; entity-resolution corpus; multi-hop
retrieval and graph/vector fusion regression suite

**Target Platform**: Container-friendly Linux API and workers with Neo4j service; reproducible
local Docker Compose dependencies

**Project Type**: Modular backend graph extraction, lifecycle, and retrieval feature

**Performance Goals**: 95% of graph-enriched interactive retrievals complete within 4 seconds
under the documented workload; bounded traversal/profile defaults remain configurable and
subject to evaluation

**Constraints**: No arbitrary generated Cypher; no cross-tenant entity identity; every fact
requires active source support; permissions apply to seeds, traversal, relationships,
supporting chunks, and delivery; graph evidence cannot bypass citation validation or replace
source text

**Scale/Scope**: Schema-validated extraction, conservative tenant-local resolution, Neo4j
lifecycle synchronization, bounded graph retrieval, evidence resolution, and Feature 003
candidate integration; excludes answer generation and unconstrained graph analytics/editing

## Constitution Check

*GATE: Passed before Phase 0; re-evaluated after Phase 1.*

| Constitution requirement | Compliance |
|---|---|
| Modular architecture | Extraction, schema validation, resolution, contribution publication, Neo4j access, traversal, chunk evidence resolution, and retrieval fusion are separate modules. |
| Enterprise security | Tenant and document permissions are mandatory in every Neo4j query and source-chunk lookup. No browser tenant override is trusted. |
| Graph integrity | Relationships are evidence-backed assertions. Every node/edge retains source-chunk/publication provenance and active-support state. |
| Cypher safety | All graph access uses versioned, parameterized, allow-listed templates. Model output produces validated data, never Cypher. |
| Reliable reprocessing | Document graph contributions are isolated and atomically activated; failed runs do not replace the prior graph contribution. |
| Bounded retrieval | Maximum depth, path/node/relationship/support-chunk/final-result counts are validated and propagated through each query template. |
| Retrieval quality | Graph output is only an additional ranked candidate signal, then participates in normal deduplication, reranking, diversity, and source citation validation. |
| Deletion | Publication revocation precedes idempotent cleanup of contribution provenance and orphaned graph entities/relationships. |
| Testing | Schema, resolution, provenance, tenant isolation, parameter safety, multi-hop, lifecycle, deletion, and graph/vector merge tests are release gates. |
| Observability | Safe counts, bounds, provider/schema versions, timing, retries, and truncation are traced without source or unrestricted graph content. |

No justified violations are required.

## Project Structure

### Documentation (this feature)

```text
specs/004-knowledge-graph/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── contracts/
    ├── api-contract.md
    └── graph-contracts.md
```

### Source Code (repository root)

```text
apps/backend/src/nexus/graph/
├── api/
├── config.py
├── schemas/
│   ├── extraction.py
│   ├── entity.py
│   ├── relationship.py
│   ├── provenance.py
│   └── retrieval.py
├── ports/
│   ├── extractor.py
│   ├── resolver.py
│   ├── repository.py
│   └── source_evidence.py
├── extraction/
│   ├── prompt_contracts.py
│   ├── validator.py
│   ├── mapper.py
│   └── adapters/
├── resolution/
│   ├── keys.py
│   ├── matcher.py
│   ├── decisions.py
│   └── review.py
├── neo4j/
│   ├── client.py
│   ├── constraints.py
│   ├── templates/
│   │   ├── upsert.py
│   │   ├── contribution.py
│   │   ├── seed_match.py
│   │   ├── traverse.py
│   │   └── deletion.py
│   └── repository.py
├── services/
│   ├── build.py
│   ├── publish.py
│   ├── delete.py
│   └── retrieve.py
├── retrieval/
│   ├── entity_seed.py
│   ├── traversal.py
│   ├── evidence.py
│   └── candidate_adapter.py
├── workers/
│   ├── build_tasks.py
│   └── deletion_tasks.py
└── traces/
    └── models.py

apps/backend/tests/graph/
├── unit/
├── contract/
├── integration/
├── security/
└── regression/
```

**Structure Decision**: Graph owns graph-specific extraction, resolution, Cypher templates,
lifecycle, traversal, and evidence resolution. It integrates through Feature 002 source and
Feature 003 retrieval interfaces, avoiding direct dependencies on UI or answer-generation
modules. LangChain integration is an adapter/tooling layer, not the authorization boundary.

## Entity and Relationship Model

The initial entity allow-list covers `Person`, `Organization`, `Product`, `Project`, `Document`,
`Location`, `Date`, `Concept`, and `Event`. The initial relationship allow-list contains
typed, directed relations such as `MENTIONS`, `AFFILIATED_WITH`, `OWNS`, `WORKS_ON`,
`LOCATED_IN`, `PART_OF`, `RELATED_TO`, `OCCURRED_ON`, and `CREATED_BY`. Exact relation and
direction definitions are versioned and schema-validated.

Extraction output contains entity type, normalized name, aliases, attributes, confidence,
span/chunk reference, relationship type, subject/object references, relation evidence quote
or span, and extractor/schema version. Raw model fields outside the versioned Pydantic schema
are rejected.

## Entity Resolution

Resolution is tenant-local and conservative:

1. Generate deterministic candidates by strong identifier, normalized exact key, alias, and
   typed fuzzy/embedding similarity.
2. Reject cross-tenant candidates and incompatible entity types.
3. Auto-merge only above a versioned strong threshold with no conflicting attributes.
4. Keep same-name/conflicting entities separate and record an ambiguous decision.
5. Persist aliases and mention links to the canonical entity.
6. Permit audited correction jobs to split or merge entities while preserving old decision
   provenance.

Stable entity IDs derive from tenant ID, canonical entity type, and an immutable resolution
identity. Stable relationship IDs derive from tenant, resolved subject/object IDs, normalized
relation type, and a deterministic assertion identity; per-document support is stored as
separate contribution/provenance edges.

## Contribution Lifecycle and Provenance

Each document publication produces an immutable graph `Contribution`:

1. Celery build loads only published authorized source chunks.
2. Structured extraction and validation produce mentions/assertions.
3. Resolution maps mentions to canonical tenant entities.
4. Neo4j writes contribution-scoped `:Entity`, `:RelationshipAssertion`, `:Mention`, and
   `:Evidence` links in a transaction.
5. PostgreSQL records run counts, versions, and a staged contribution ID.
6. Completeness checks verify every assertion has active source evidence.
7. PostgreSQL switches the document's active graph contribution pointer transactionally.
8. Retrieval selects only active contribution edges. Prior contributions are cleaned later.

Failed builds are not activated. Reprocessing creates a new contribution. Successful activation
supersedes the prior contribution, and stale cleanup is idempotent. Deletion deactivates the
document contribution first, then removes its source support and runs orphan cleanup.

## Neo4j Isolation and Cypher Safety

Every graph write/query parameter includes trusted `tenant_id`. Unique constraints are
composite over tenant scope and stable identity. Neo4j query code is selected from a registry
of allow-listed template identifiers; model output cannot select or provide query text.

Parameters are value-bound by the official driver. Dynamic labels and relationship types are
mapped from schema enums to server-side template constants, never interpolated from user or
model input. Traversal depth, path count, node count, relationship count, and support count are
validated before constructing a bounded template.

LangChain graph tooling may adapt model structured outputs or graph context, but no
`LLMGraphTransformer`, query chain, or generated Cypher path is permitted to bypass repository
templates, tenant filters, or permissions.

## Retrieval and Graph/Vector Fusion

1. Extract potential entities from the user query using a versioned entity-linking adapter.
2. Also accept only already-authorized entities/chunks from Feature 003 vector results.
3. Match seeds in Neo4j using tenant, active-contribution, and allowed-document filters.
4. Traverse allowed relationship types to configured depth and caps.
5. For every path, resolve `:SUPPORTED_BY` references to active authorized source chunks.
6. Reject paths with no currently authorized support; revalidate source permission before
   evidence delivery.
7. Convert supported source chunks into Feature 003 `RankedSignal` candidates tagged `graph`.
8. Feature 003 RRF receives vector and graph ranks, deduplicates by stable chunk ID, and
   preserves both vector and graph provenance paths.
9. Normal reranking, diversity, citation, and final evidence validation apply unchanged.

Graph edges, path summaries, and extracted relation text are diagnostic/path metadata only.
Evidence and citations reference source chunks.

## Observability and Safety Limits

Initial limits are configurable profiles rather than constants: for example maximum seed
entities 10, depth 2, 100 paths, 100 nodes, 150 relationships, 40 support chunks, and 12 final
graph-derived candidates. Profiles must enforce positive finite bounds.

Traces include schema/model/resolver/traversal-template versions, counts, depth, truncation,
provider usage, timing, and safe errors. They exclude raw source content, full graph dumps,
unrestricted paths, secrets, and generated query text.

## Phase 0 Research

See [research.md](./research.md) for decisions on Neo4j/LangChain boundaries, extraction
schemas, conservative resolution, stable IDs, contribution activation, Cypher safety, source
resolution, traversal limits, and graph/vector fusion. All planning decisions are resolved.

## Phase 1 Design

- Entity, relationship, contribution, provenance, and trace model:
  [data-model.md](./data-model.md)
- Graph lifecycle and retrieval HTTP contracts: [contracts/api-contract.md](./contracts/api-contract.md)
- Extraction, Neo4j, Cypher, LangChain, and retrieval contracts:
  [contracts/graph-contracts.md](./contracts/graph-contracts.md)
- Validation procedure: [quickstart.md](./quickstart.md)

### Post-design Constitution Check

The design passes all applicable gates. Neo4j access is tenant-scoped and parameterized;
relationships require active source support; graph contributions publish atomically; deletion
and reprocessing are idempotent; traversal is bounded; graph candidates use Feature 003's
permission-safe fusion and source citation path; and model output can neither execute Cypher nor
bypass document permissions.

## Complexity Tracking

No constitution violations or exception justifications are required.
