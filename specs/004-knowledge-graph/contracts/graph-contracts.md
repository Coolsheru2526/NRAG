# Graph Contracts

## Entity extraction protocol

```text
extract(chunk_batch, schema_version, config) -> ExtractionResult
```

Input chunks contain only trusted tenant, publication, chunk, source reference, and authorized
text. Output is Pydantic-validated `EntityMention[]` and `RelationshipCandidate[]`. The model
must not emit Neo4j IDs, Cypher, labels, relationship type text outside the schema enum, or
permission scope.

## Extraction schemas

`EntityMention`: mention ID, type enum, surface form, normalized form, aliases, attributes
object, confidence, source span, chunk/document/publication references, provider/model version.

`RelationshipCandidate`: subject mention reference, object mention reference, relation enum,
evidence span/quote, confidence, inverse or temporal qualifier when schema-defined, and the
same source provenance.

Unknown fields and unknown enum values are rejected.

## Resolution protocol

```text
resolve(tenant_id, mentions, schema_version, resolver_config) -> ResolutionResult
```

Input/output remains tenant-bound. Results contain canonical entity assignments and a
`merge`, `no_merge`, or `ambiguous` decision record for each candidate. Strong identifiers and
same-tenant exact aliases are the only automatic evidence accepted without additional
conflict checks.

## Repository protocol

Allowed operations:

- Stage contribution
- Upsert tenant entity/mention from a validated command
- Upsert relation assertion and support edge
- Activate contribution pointer
- Match authorized seed entities
- Traverse an allow-listed bounded template
- Resolve active source support
- Revoke publication
- Delete contribution/support/orphans

Repositories accept typed commands and trusted permission context, not arbitrary graph strings.

## Cypher template registry

Every operation has a stable template ID and fixed Cypher text. Parameters are:

- `tenant_id`
- `allowed_document_ids` / publication IDs / ACL version
- entity/chunk/source IDs
- allow-listed relation enum values represented by safe fixed branches
- validated numeric `max_depth`, `max_paths`, `max_nodes`, `max_supports`

No template accepts raw Cypher, label names, property names, ordering expressions, or filter
syntax from requests/models. Dynamic traversal depth is validated and interpolated only through
a bounded compiled-template registry entry if parameter binding is unsupported.

## LangChain integration

The official Neo4j/LangChain adapter may:

- Convert validated graph records or schema documents
- Assist structured extraction into Pydantic models
- Map bounded repository results into application graph documents

It must not:

- Execute model-generated Cypher
- Select unrestricted relationship/label types
- Access Neo4j without the tenant-scoped repository
- Override document ACL or active-publication checks
- Return graph nodes/edges as final evidence

## Query entity identification

`identify_query_entities(query, tenant_context, limits)` returns only schema-valid entity
candidates and safe match scores. It never receives unrestricted graph access. Candidates are
looked up using the seed-match template and trusted tenant/document filters.

## Graph search provider

```text
search_graph(plan, permission_filter, limits) -> RankedSignal[]
```

The provider combines query/entity seeds with authorized vector-linked entities, calls the
bounded traversal template, resolves support chunks, and returns Feature 003-compatible
candidates. It never returns an unsupported edge as evidence.

## Source evidence resolver

Input graph assertion/path support IDs and trusted ACL. Output source chunks only after active
document/publication and permission checks. Any missing, stale, conflicting, or unauthorized
support removes that fact from the candidate path.

## Contribution publication

Validation manifest includes extracted count, resolved entity count, assertion count, support
count, schema/model versions, and source digest coverage. Only a valid staged contribution may
be activated by switching the PostgreSQL pointer.

## Deletion contract

Deletion first revokes visibility, then executes per-layer operations by template IDs:
support/mention edges, contribution links, orphan assertions/entities, and metadata. Each step
uses tenant and document/contribution identity and is idempotent.
