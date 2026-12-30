# Pipeline and Provider Contracts

## Parser

`parse(TrustedSource, pipeline) -> CanonicalDocument`

The Docling adapter handles layout-aware document/office/HTML content. Image, audio, and video
adapters emit the same canonical block schema. Raw parser output is not used downstream.

## Enrichment providers

- `OcrProvider.recognize(image, config) -> text regions + bbox + confidence`
- `VisionProvider.describe(image, context, config) -> structured description/facts`
- `TranscriptionProvider.transcribe(audio, config) -> timestamped segments`
- `EmbeddingProvider.embed(texts, config) -> one validated vector per input`

Default OCR is PaddleOCR. Other providers are configured interfaces. Output includes provider,
model/version, configuration fingerprint, usage, and safe confidence/error metadata.

## Object storage

Only trusted services perform `put/get/verify/delete` in MinIO/S3. Keys are opaque and
owner-scoped. Browser uploads pass through API validation and cannot receive broad storage
credentials. Content digest is verified after upload.

## Canonical normalization

Every provider output validates as `CanonicalDocument`/`CanonicalBlock`. Location fields are
optional and never fabricated. Unsupported raw fields are rejected rather than silently promoted.

## Chunker

`chunk(canonical, config) -> ParentChunk[] + ChildChunk[]`

Structure-first boundaries preserve tables/code-like/short units, then bounded semantic
splitting creates children. Stable IDs are deterministic from owner/source/pipeline and
structure/content identity.

## Indexer

Indexing creates Qdrant document points tagged with staging publication ID and `active=false`.
Completeness validates expected child count, point count, payload schema, owner filters, and
provider fingerprint. Only the publication service may switch active visibility.

## Graph contribution contract

The staged graph build receives only published source blocks and produces validated entities,
relationship assertions, support IDs, and contribution metadata. It cannot choose Neo4j
template text. Publication activates the graph contribution alongside the document publication
pointer.

## Job task

Celery messages contain owner scope, source/run/stage IDs, expected stage fingerprint, and
attempt token. Workers reload trusted records, verify state, and use bounded retry. They never
carry secrets, source content, or browser-provided tenant/owner identity.
