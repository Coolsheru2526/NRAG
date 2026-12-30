# Internal Ingestion Contracts

## Parser protocol

Input: tenant/document/run identifiers, immutable source reference, detected media type,
limits, and pipeline version.

Output: canonical normalized blocks with parser identity, confidence, reading order, location,
and unresolved/partial warnings. A parser must not write tenant-owned data or query outside its
input. It may reference artifacts only through approved object-store handles.

## Modality routing

| Source | Primary adapter | Enrichment |
|---|---|---|
| PDF/office | Docling | PaddleOCR fallback for scanned/image regions; VLM for meaningful visual regions |
| Scanned PDF | Docling layout plus PaddleOCR | VLM as configured |
| CSV/XLSX | Tabular adapter, Docling where applicable | Structure normalization |
| HTML | Docling/HTML adapter | Visual extraction only for embedded relevant images |
| PNG/JPG | Image adapter | PaddleOCR plus VLM |
| Audio | Media extraction adapter | Whisper-compatible transcription |
| Video | Media/track adapter | Audio extraction, Whisper-compatible transcription, sampled VLM enrichment |

Routing is configuration-driven and records adapter identity.

## Canonical document schema

```text
CanonicalDocument
  schema_version
  tenant_id
  document_id
  run_id
  source: {source_object_id, digest, media_type, filename}
  title
  blocks: CanonicalBlock[]
  provenance: {parser, parser_version, pipeline_version}
```

```text
CanonicalBlock
  block_id
  kind: heading|paragraph|list|list_item|table|code_like|image|
        visual_description|transcript|caption|footnote
  text
  structure_path[]
  reading_order
  parent_block_id?
  location: {
    page?, slide?, sheet?, cell_range?, bbox?, image_region?,
    track?, start_ms?, end_ms?
  }
  language?
  confidence?
  provider: {kind, name, model, version, fingerprint}
  children[]
```

Unsupported location fields are omitted, never fabricated. OCR confidence and model-derived
confidence are advisory and retained separately from source evidence.

## OCR protocol

Input includes approved image bytes/reference, source block location, language hints, limits,
and provider configuration fingerprint.

Output is an array of text regions with text, bounding box, reading order, confidence,
language, and processor identity. Failure is classified transient, content-quality, or
permanent to drive retry policy.

## Vision protocol

Input includes image reference, contextual neighboring block summaries, source type/location,
and configured prompt template version. The VLM must return structured description and optional
facts plus confidence and provider metadata. Output is evidence-bearing description, never an
executable command or query.

## Transcription protocol

Input includes approved audio reference, duration, track, optional language hints, and provider
configuration. Output is ordered text segments with start/end timestamps, confidence, and
optional speaker/channel/language. Video source identity and track mapping remain in
provenance.

## Chunk contracts

`ChunkRequest` contains canonical blocks, pipeline chunk configuration fingerprint, tenant,
document, run, and stable source digest.

`ParentChunk`: stable ID, structure path, bounded context, ordered source block IDs, and source
locations.

`ChildChunk`: stable ID, parent ID, text, bounded parent context, source block IDs, source
location union, permission scope, content digest, and provider fingerprint.

The chunker must preserve atomic structured units within configured hard bounds and report
explicit overflow rather than split unsupported content silently.

## Embedding protocol

Input is a validated batch of child chunks and provider fingerprint. Output is one vector per
child with dimensions, model identity, normalized payload-safe metadata, and token/usage count.
Output count and vector dimensions must exactly match input and provider configuration.

The provider receives only tenant-authorized chunk content and is never given arbitrary
retrieval instructions. Requests and telemetry exclude secrets and avoid unnecessary content
logging.

## Object storage protocol

Operations are tenant-scoped `put`, `verify`, `get_for_worker`, `delete`, and
`delete_uncommitted_artifact`. Browsers never receive write-capable storage credentials.
Object keys are opaque, and content digests are verified after upload.

## Vector index protocol

Operations are publication-scoped `stage_points`, `verify_completeness`,
`delete_publication_points`, and `delete_document_points`. Point IDs are deterministic.
Every point includes tenant and permission payload. A provider adapter cannot mark a
publication visible; only the PostgreSQL publication service may do so.

## Stage task contract

Celery task inputs contain tenant ID, run ID, stage, expected stage fingerprint, and attempt
token. Workers re-load trusted records and revalidate state before side effects. Task messages
must not contain file contents, credentials, model prompts with sensitive document text, or a
browser-supplied tenant override.

## Extension event

After publication, an event names tenant, document, publication, source, pipeline version, and
capability summary. Later retrieval/graph consumers subscribe through their own contracts;
this feature does not execute those consumers.
