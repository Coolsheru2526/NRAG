# Phase 0 Research: Multimodal Document Ingestion

## Layout parsing and adapter boundary

- **Decision**: Use Docling as the primary layout-aware parser for PDF, office, and HTML-like
  structured sources, exposed through a `Parser` protocol. Modality-specific adapters handle
  CSV, standalone images, audio, and video.
- **Rationale**: Docling provides a common structure-oriented route, while adapters keep
  unsupported formats and preprocessing from leaking into a single service.
- **Alternatives considered**: One universal parser increases adapter conditionals and hides
  modality semantics. Separate parsers for every office type duplicate normalization logic.

## OCR strategy

- **Decision**: PaddleOCR is the default OCR implementation and fallback for detected scans or
  low-confidence image text. OCR outputs text blocks, confidence, language, and bounding boxes.
- **Rationale**: A dedicated adapter preserves layout metadata and can be replaced without
  changing normalization or chunking.
- **Alternatives considered**: OCR at upload time blocks the acknowledgement path. OCR through
  provider-specific fields would contaminate the canonical schema.

## Visual enrichment

- **Decision**: A configurable VLM port receives image region, neighboring structure, and safe
  prompt metadata, returning description, extracted facts, confidence, and provider identity.
- **Rationale**: Charts and diagrams need more than OCR, but the product must not depend on one
  model or vendor.
- **Alternatives considered**: OCR-only visual extraction loses diagrams. Hardcoded model calls
  violate maintainability and provider flexibility.

## Audio and video transcription

- **Decision**: A Whisper-compatible protocol accepts extracted audio and returns segments,
  timestamps, optional speaker/channel and language, and model metadata.
- **Rationale**: The protocol supports local and hosted compatible implementations without
  coupling the domain to a model distribution.
- **Alternatives considered**: Synchronous transcription harms upload response and retry
  control. Video frame-only processing misses spoken content.

## Canonical normalization

- **Decision**: All adapters emit a Pydantic canonical document containing ordered blocks:
  heading, paragraph, list, table, code-like, image, visual description, transcript, caption,
  and footnote. Each block carries stable local identity and available location/provenance.
- **Rationale**: Chunking and later retrieval consume one schema rather than parser-specific
  structures.
- **Alternatives considered**: Persisting raw parser trees creates tight coupling and unstable
  migrations. Flattening early loses tables and location semantics.

## Chunking

- **Decision**: Structure-first splitting creates parent section units, then semantic splitting
  creates children. Tables, short lists, and code-like units remain atomic unless they exceed
  a configured hard maximum, then use safe row/block boundaries.
- **Rationale**: Structural boundaries protect meaning, while semantic boundaries improve
  retrieval precision within long sections.
- **Alternatives considered**: Token-window splitting ignores source structure. Pure semantic
  splitting can break tables and is less deterministic.

## Stable identifiers

- **Decision**: Block, parent, and child IDs derive from tenant-scoped source digest,
  normalized source path, structural identity, content hash, and pipeline chunking fingerprint.
- **Rationale**: Safe retries reproduce identifiers without reliance on random worker timing.
- **Alternatives considered**: Database sequences are stable only after insertion and encourage
  duplicates. Random UUIDs make stage retries non-idempotent.

## Orchestration

- **Decision**: Celery owns asynchronous stage dispatch with Redis as broker initially.
  Database stage records and result digests are the durability source; Redis locks and Celery
  results remain transient.
- **Rationale**: This matches the requested stack and gives bounded retries without making
  Redis the system of record.
- **Alternatives considered**: One long task is difficult to resume. A custom worker scheduler
  duplicates Celery's delivery and retry behavior.

## Object storage

- **Decision**: Store immutable originals by tenant and source-object UUID in private
  MinIO/S3-compatible buckets, with server-side encryption and short-lived worker access.
- **Rationale**: S3 semantics support production migration and object identity while keeping
  browser access out of the trust boundary.
- **Alternatives considered**: Database blobs burden PostgreSQL and complicate streaming.
  Filesystem storage is difficult to secure and scale across workers.

## Embeddings and vector index

- **Decision**: A provider-configurable `EmbeddingProvider` batches child chunks. Qdrant
  stores deterministic point IDs plus tenant, permission, document, publication, chunk, parent,
  source, and location payloads.
- **Rationale**: Provider changes remain explicit pipeline versions and payloads preserve the
  future retrieval authorization boundary.
- **Alternatives considered**: Embedding at upload time cannot support replacement providers.
  Storing only vectors would lose permission and provenance controls.

## Atomic publication

- **Decision**: Index each run in a Qdrant publication namespace marked unpublished; switch a
  PostgreSQL current-publication pointer only after completeness checks. Retrieval reads only
  the active pointer ID.
- **Rationale**: A single transactional switch avoids exposing partially indexed data across
  distributed stores.
- **Alternatives considered**: Qdrant-only activation risks metadata/index divergence.
  Replacing points in place makes rollback unsafe.

## Deletion

- **Decision**: Revoke publication immediately, then track idempotent per-layer deletion for
  Qdrant, chunks, normalized artifacts, and original object storage. Retain safe audit history.
- **Rationale**: Visibility is removed first while failures remain retryable and verifiable.
- **Alternatives considered**: Best-effort deletion cannot prove completion. Immediate hard
  deletion loses operational evidence and cannot recover from transient layer failures.
