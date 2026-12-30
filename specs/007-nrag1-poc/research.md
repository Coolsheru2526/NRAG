# Phase 0 Research: NRAG1 POC

## POC architecture

- **Decision**: Use a modular monolith backend plus one Celery worker family and one Next.js
  frontend instead of multiple deployables.
- **Rationale**: This demonstrates all boundaries while minimizing deployment and debugging
  overhead.
- **Alternatives considered**: Microservices add orchestration not needed for one owner.

## PostgreSQL authority and external stores

- **Decision**: PostgreSQL is authoritative for users, sources, jobs, publications, chunks,
  graph lifecycle, memory, consent, runs, and audit. MinIO, Qdrant, Neo4j, Redis, and
  checkpoint state are synchronized derived systems.
- **Rationale**: Central lifecycle state supports atomic publication, review, and deletion.
- **Alternatives considered**: Vector/graph-first authority makes reindex and deletion weak.

## Ingestion

- **Decision**: Unstructured is the default optional element parser for PDF, office, HTML,
  Markdown, and text-like files, with Docling-compatible local parsing as the fallback;
  PaddleOCR handles scan/image text fallback; configurable Whisper-compatible and VLM adapters
  enrich media/images.
- **Rationale**: Provider ports keep the demo broad without custom production infrastructure.
- **Alternatives considered**: Implementing modality parsers directly creates coupling.
- **Alternatives considered**: Using only one parser reduces setup, but loses the complementary
  element extraction and layout-aware paths.

## Chunking

- **Decision**: Normalize all parser output, split by document structure, then apply bounded
  semantic splitting. Preserve tables and short structured blocks where possible.
- **Rationale**: Demonstrates correct parent-child behavior while remaining deterministic.
- **Alternatives considered**: Fixed token windows are simple but lose multimodal structure.

## Publication

- **Decision**: Stage Qdrant and graph contributions under an unpublished version and switch
  one PostgreSQL `active_publication_id` after completeness checks.
- **Rationale**: It prevents partial visibility across distributed stores.
- **Alternatives considered**: In-place updates cannot safely roll back.

## Dense and sparse vectors

- **Decision**: Use named Qdrant dense and sparse vectors on one document collection. A sparse
  encoder produces BM25-compatible token weights.
- **Rationale**: One payload filter and point identity apply to both signals.
- **Alternatives considered**: A separate search engine duplicates permissions and operations.

## HyDE, fusion, and reranking

- **Decision**: HyDE and expansion are conditional bounded signals; original query always runs.
  RRF uses `k=60`; BGE Reranker v2 M3 is the default behind `RerankerProvider`.
- **Rationale**: RRF does not require score calibration and BGE can be benchmarked/replaced.
- **Alternatives considered**: Weighted raw scores are model-specific and unstable.

## Graph extraction and Cypher

- **Decision**: Use Pydantic extraction schemas, conservative same-owner resolution, Neo4j
  contribution nodes, and a fixed template registry. LangChain integration is an adapter only.
- **Rationale**: It demonstrates GraphRAG while preventing generated Cypher and unsupported
  facts.
- **Alternatives considered**: Natural-language query chains violate graph safety.

## Agent orchestration

- **Decision**: LangGraph uses fixed typed nodes and typed enum routers. It allows two retrieval
  refinements and one answer-only regeneration, then abstains.
- **Rationale**: The POC demonstrates self-correction and termination visibly.
- **Alternatives considered**: Tool-calling agents cannot provide the same deterministic route
  audit.

## Grounding and citations

- **Decision**: Answer generation emits structured claim-to-source IDs; grounding and citation
  validators resolve those IDs against exact selected active chunks.
- **Rationale**: Makes unsupported claims testable and avoids regex-only citations.
- **Alternatives considered**: Final prose-only validation is less precise.

## Memory

- **Decision**: LangGraph checkpoint state is bounded short-term memory; PostgreSQL is the
  authoritative structured-memory store; a dedicated Qdrant collection holds semantic memory.
- **Rationale**: Clear separation avoids memory becoming enterprise evidence.
- **Alternatives considered**: One shared vector collection risks accidental citations.

## Frontend

- **Decision**: Next.js App Router uses server-protected layouts, a typed API client, and
  visible upload/chat/citation/trace/memory states.
- **Rationale**: It makes all advanced behavior demonstrable in a single local UI.
- **Alternatives considered**: CLI-only reduces setup but fails the frontend requirement.

## Local operations

- **Decision**: Docker Compose runs PostgreSQL, Redis, MinIO, Qdrant, and Neo4j; backend,
  worker, and frontend run as local project commands initially.
- **Rationale**: This shortens code/image iteration and remains reproducible.
- **Alternatives considered**: Fully containerized applications add slower build loops.

## Provider configuration

- **Decision**: Every OCR/VLM/ASR/LLM/embedding/reranker adapter has provider name, model,
  version, endpoint reference, timeout, batch, and budget settings. Secrets are configuration
  references, never pipeline metadata.
- **Rationale**: POC experiments can swap providers without changing domain behavior.
- **Alternatives considered**: Hardcoded hosted APIs reduce setup but block comparison.
