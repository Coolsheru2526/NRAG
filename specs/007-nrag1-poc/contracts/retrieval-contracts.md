# Retrieval and Graph Contracts

## Permission filter

One immutable filter builder produces:

```text
owner_id == trusted owner
active_publication == true
publication is active
permission key matches trusted workspace
metadata filters are allow-listed
```

Dense, sparse, HyDE, expanded-query, and graph-support searches use the same owner/publication
boundary. Missing ACL/publication metadata fails closed.

## Retrieval stages

```text
plan -> dense + sparse
     -> optional expanded queries
     -> optional HyDE
     -> optional graph candidate
     -> RRF -> deduplicate -> parent expand -> rerank
     -> diversity -> evidence -> permission revalidation
```

RRF uses one-based rank and configured `k`; graph is one additional ranked signal. Deduplication
uses stable chunk ID first, then bounded normalized-content comparison.

## Reranker

```text
rerank(original_question, candidates, limit, timeout) -> scored candidates
```

BGE Reranker v2 M3 is the initial adapter. Failure falls back to fused ranking with a degraded
trace. Any alternative implements the same provider contract.

## Graph

Structured extraction output is schema validated. Neo4j repository methods use only versioned
parameterized templates:

- stage/merge validated entities and assertions
- activate contribution
- match owner-scoped seeds
- bounded traverse
- resolve active support chunks
- delete contribution/support/orphans

Depth/path/node/relation/support/result values are bounded. Model output cannot supply Cypher,
labels, relation/property expressions, or owner scope. Returned graph candidates resolve to
source chunk IDs; path/edge text is trace metadata, never evidence.

## Retrieval result

Every final evidence item contains stable chunk, parent, document, source, publication, owner,
source location, provenance signals, fused/rerank scores, and citation key. A memory item,
HyDE passage, rewritten query, or graph relation is not serializable as evidence.
