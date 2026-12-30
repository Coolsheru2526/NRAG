# Phase 0 Research: Knowledge Graph and GraphRAG

## Neo4j and LangChain boundary

- **Decision**: Use Neo4j as the graph store and official Neo4j/LangChain integration only in
  adapter and graph-building conveniences that consume validated structured data.
- **Rationale**: This avoids duplicating supported graph integration while preserving explicit
  application ownership of schemas, tenant filters, and Cypher allowlists.
- **Alternatives considered**: Let a natural-language Cypher chain query Neo4j directly, which
  is unsafe and hard to bound. Avoiding Neo4j integration entirely duplicates mature tooling.

## Structured extraction

- **Decision**: Extraction model output is validated by Pydantic schemas with allow-listed
  entity/relationship enums, source spans, confidence, and provenance.
- **Rationale**: Structured validation prevents unconstrained properties and relationship types
  from becoming graph schema.
- **Alternatives considered**: Free-form JSON offers flexibility but permits schema drift and
  missing evidence. Unstructured triples are difficult to resolve and audit.

## Entity resolution

- **Decision**: Resolve only within tenant scope using strong identifiers, exact normalized
  aliases, typed similarity, and conservative conflict rules. Ambiguous matches remain
  separate and reviewable.
- **Rationale**: This maximizes useful consolidation without treating uncertain same-name
  entities as identical.
- **Alternatives considered**: Global resolution risks cross-tenant conflation. Aggressive
  semantic merging creates unsupported graph paths.

## Stable IDs

- **Decision**: Derive tenant-prefixed stable IDs from normalized entity identity and immutable
  resolution keys; assertion IDs include typed subject/relation/object/assertion identity.
- **Rationale**: Safe retries and reprocessing do not duplicate graph facts.
- **Alternatives considered**: Neo4j internal IDs are not durable external identities. Random
  IDs make replay idempotency and source reconciliation harder.

## Provenance

- **Decision**: Model source support as explicit `SUPPORTED_BY` relationships and contribution
  links to document publication and stable chunk IDs. Path output always resolves to source
  chunk evidence.
- **Rationale**: Nodes/edges without evidence cannot be treated as source-grounded facts.
- **Alternatives considered**: Storing a single source list property loses support lifecycle
  and makes deletion harder.

## Reprocessing and deletion

- **Decision**: Build isolated graph contributions and atomically switch an active contribution
  pointer in PostgreSQL. Delete visibility first, then remove support/contribution data and
  orphaned graph facts idempotently.
- **Rationale**: Neo4j writes cannot partially become retrieval-visible.
- **Alternatives considered**: In-place mutation risks mixed old/new facts. Immediate hard
  deletion is not safely retryable.

## Cypher safety

- **Decision**: A registry exposes versioned, fixed Cypher templates with driver-bound
  parameters. Model, route, and browser input cannot select query text or dynamic labels.
- **Rationale**: This enforces bounded, auditable, parameterized access.
- **Alternatives considered**: Query generation is incompatible with the constitution. String
  concatenation permits injection and unbounded traversal.

## Vector-to-graph and query seeding

- **Decision**: Seed from query entity linking and entities already linked to authorized
  vector-retrieved chunks. Both pass through the same tenant/publication filters.
- **Rationale**: Query-only linking is sparse; vector-linked entities improve recall without
  widening access.
- **Alternatives considered**: Global entity embeddings can expose names across tenants.
  Free-text Neo4j matching makes permissions difficult to reason about.

## Bounded traversal

- **Decision**: Bound depth, seed count, path count, node/edge counts, support chunks, and final
  graph candidates. Use shortest or relevance-ordered paths with deterministic ties.
- **Rationale**: Dense neighborhoods and cycles can otherwise dominate latency and context.
- **Alternatives considered**: Unbounded variable-length traversal is costly and unsafe.

## Graph/vector evidence fusion

- **Decision**: Graph traversal resolves support chunks into Feature 003 ranked candidates.
  Common RRF, deduplication, reranking, diversity, and citation validation then process them.
- **Rationale**: Graph is an additional retrieval source, not an alternate authority.
- **Alternatives considered**: Returning relationship summaries directly weakens grounding.
  A separate graph ranking path would duplicate permission and citation logic.
