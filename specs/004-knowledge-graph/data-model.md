# Data Model: Knowledge Graph and GraphRAG

## PostgreSQL orchestration metadata

### Graph Run

| Field | Type | Rules |
|---|---|---|
| id | UUID | Primary key |
| tenant_id, document_id, publication_id | UUID | Trusted tenant/source scope |
| graph_schema_version, extractor_version | string | Required |
| resolution_version | string | Required |
| state | enum | queued/running/validated/staging/active/failed/cancelled/deleting/deleted |
| attempt_count, mention_count, relation_count | int | Non-negative |
| contribution_id | string | Neo4j contribution stable ID |
| safe_error_code | string | Nullable |
| started_at, completed_at, created_at | timestamp | UTC |

### Document Graph Pointer

Fields: tenant/document/publication, `active_contribution_id`, prior contribution, switched_at,
and version. This pointer is the retrieval visibility boundary. Neo4j presence alone never
makes a contribution active.

### Resolution Decision and Review

Fields: tenant, candidate entity IDs, decision (`merge`, `no_merge`, `ambiguous`), score,
evidence feature summary, extractor/resolver versions, reviewer/decision, and audit timestamps.
Sensitive raw source content is not required in the decision record.

## Neo4j labels and properties

### Entity

Properties: `id`, `tenant_id`, `type`, `canonical_name`, `normalized_name`, `attributes_json`,
`aliases`, `resolution_version`, `active`, `created_at`, `updated_at`.

Constraints: unique `(tenant_id,id)`, indexed `(tenant_id,normalized_name,type)`, active-state
index. Global entity identity across tenants is prohibited.

### Entity Mention

Properties: `id`, `tenant_id`, `entity_id`, `type`, `surface_form`, `normalized_form`,
`source_chunk_id`, `document_id`, `publication_id`, `contribution_id`, `span`, `confidence`,
and extractor/schema version.

### Relationship Assertion

Properties: `id`, `tenant_id`, `subject_entity_id`, `object_entity_id`, `type`, `assertion_text`
or evidence summary, `confidence`, `extractor/schema version`, `active`, and creation time.

The node/relationship is typed by an allow-listed logical relation. Native Neo4j relationship
type is mapped from fixed schema constants.

### Contribution

Properties: `id`, `tenant_id`, `document_id`, `publication_id`, `graph_schema_version`,
`extractor_version`, `resolution_version`, `state`, and timestamps.

### Provenance edge types

- `MENTIONED_IN`: mention/entity to source chunk
- `SUPPORTED_BY`: relationship/entity claim to source chunk
- `CONTRIBUTED_BY`: graph element assertion to contribution
- `ALIAS_OF`: alias/mention to canonical entity
- `SUBJECT_OF` / `OBJECT_OF`: entities to relationship assertion

Support edges retain tenant, document, publication, chunk, contribution, source reference,
and active state.

## Neo4j relationship constraints

- Every node and relationship data write contains `tenant_id`.
- Every support path requires `SUPPORTED_BY` source-chunk evidence.
- Every retrieval-visible relationship references exactly one allow-listed relation type and a
  current active contribution.
- Every contribution is associated with exactly one document publication and graph version.
- Cross-tenant `ALIAS_OF`, relationship, or support edges are prohibited by repository
  validation and query predicates.

## Traversal result

Fields: seed IDs, path ID, ordered entities, ordered relationship assertion IDs, depth,
support chunk IDs, active document IDs, authorization scope, path score, bounded rank, and
truncation marker. Raw Neo4j objects are not returned outside the adapter.

## Graph retrieval candidate

Fields compatible with Feature 003: stable chunk ID, tenant, document, publication, source,
parent/location, source-backed text resolved later, signal `graph`, rank/score, and graph
provenance containing seed, relationship IDs, path, and contribution versions.

Path text or relationship assertion text cannot populate the citation/evidence body.

## Deletion layer record

Fields track `visibility`, `support_edges`, `mention_edges`, `contribution_nodes`,
`orphan_relationships`, `orphan_entities`, and `postgres_metadata`, each with state, attempts,
safe error, and completion time.
