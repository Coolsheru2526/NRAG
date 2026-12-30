# Quickstart: Knowledge Graph and GraphRAG Validation

## Prerequisites

- Features 001-003 operational
- Neo4j running in a local Docker Compose service
- PostgreSQL with graph orchestration migrations
- Structured extraction provider configuration
- Official Neo4j/LangChain integration installed behind the repository adapter
- Versioned entity-resolution, graph fixture, and multi-hop retrieval datasets

## 1. Start and migrate

```powershell
docker compose up -d neo4j postgres redis
uv run alembic upgrade head
```

Expected: Neo4j constraints/indexes are installed by the controlled migration/setup command,
and PostgreSQL graph run/pointer/review metadata is available.

## 2. Seed published documents

Use tenant-safe Feature 002 fixtures for:

- Aliases and duplicate entities
- Same-name conflicting entities
- Supported and unsupported relationships
- Two tenants with similar names
- Reprocessed and deleted source versions
- Multi-hop graph paths and cycles
- Vector passages linked to graph entities

Expected: every fixture has active publication and stable source-chunk IDs.

## 3. Validate extraction

Run graph build for each published document and compare normalized extraction to the fixture
manifest.

Expected:

- Valid structured entities/relations are staged.
- Unknown enum values, absent evidence, and malformed output produce no graph changes.
- Every staged relationship has active source support.

## 4. Validate resolution

```powershell
uv run pytest tests\graph\regression\test_entity_resolution.py
```

Expected: at least 95% true duplicate resolution, zero tested false merges, no cross-tenant
identity, and every merge/no-merge has auditable provenance.

## 5. Validate Cypher safety and tenant isolation

```powershell
uv run pytest tests\graph\security\test_cypher_allowlist.py
uv run pytest tests\graph\security\test_tenant_isolation.py
```

Attempt injected query strings, dynamic labels, relationship names, tenant overrides, and
unbounded depth. Expected: rejected model/request values cannot select or construct Cypher,
and all cross-tenant operations are denied without mutation or disclosure.

## 6. Validate reprocessing and deletion

1. Build a first active graph contribution.
2. Build and fail a replacement with partial writes.
3. Confirm retrieval still uses the prior contribution.
4. Complete a replacement and verify atomic activation.
5. Delete the document and inject deletion failures per layer.

Expected: no partial graph publication; prior active data survives failed replacement; deletion
revokes visibility first and all unsupported graph/provenance data is removed after retries.

## 7. Validate bounded traversal

Query known multi-hop fixtures with profiles for depth, path, node, relationship, and support
limits. Include cycles and highly connected entities.

Expected: every operation stops within configured limits, truncation is recorded, and no
unauthorized path or unsupported assertion reaches source-chunk resolution.

## 8. Validate graph/vector fusion

Run:

```powershell
uv run pytest tests\graph\integration\test_vector_graph_fusion.py
uv run pytest tests\graph\regression\test_multi_hop_retrieval.py
```

Expected: graph yields an additional ranked signal; duplicate chunks merge; graph edges are
never citations; all final evidence uses authorized source content and Feature 003 reranking,
diversity, and citation validation.

## 9. Run full checks

```powershell
uv run pytest tests\graph
uv run ruff check
```

Expected: provenance, resolution, Cypher allow-list, tenant isolation, lifecycle, deletion,
and multi-hop quality failures block completion.
