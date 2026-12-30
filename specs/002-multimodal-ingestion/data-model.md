# Data Model: Multimodal Document Ingestion

## Source Object

| Field | Type | Rules |
|---|---|---|
| id | UUID | Primary key |
| tenant_id | UUID | Immutable tenant scope |
| document_id | UUID | Required document foreign key |
| bucket, object_key | string | Opaque private object address |
| original_filename | string | Sanitized display value |
| extension, declared_mime, detected_mime | string | Validated and allow-listed |
| byte_size | bigint | Positive and within configured limit |
| content_digest | string | Algorithm-qualified digest |
| storage_etag | string | Verified after upload |
| created_at | timestamp | UTC |
| deleted_at | timestamp | Nullable |

Unique key: `(tenant_id,document_id,content_digest)`. Raw object keys and credentials are never
returned to browsers.

## Pipeline Version

| Field | Type | Rules |
|---|---|---|
| id | UUID | Primary key |
| fingerprint | string | Unique immutable configuration digest |
| parser_id/version | string | Required |
| ocr_provider/model | string | Nullable/required when enabled |
| vision_provider/model | string | Nullable/required when enabled |
| transcription_provider/model | string | Nullable/required when enabled |
| embedding_provider/model/dimensions | string/int | Required for publication |
| chunking config revision | string | Required |
| schema_version | string | Required |
| created_at | timestamp | UTC |

Fingerprint input includes normalized settings but never secret values.

## Ingestion Run

| Field | Type | Rules |
|---|---|---|
| id | UUID | Primary key |
| tenant_id | UUID | Immutable |
| document_id, source_object_id | UUID | Required and same tenant |
| pipeline_version_id | UUID | Immutable |
| idempotency_key | string | Unique per tenant |
| status | enum | Valid pipeline state |
| current_stage | string | Required while active |
| attempt_count | int | Non-negative |
| celery_root_id | string | Nullable opaque correlation |
| expected_items, completed_items | int | Non-negative |
| safe_error_code | string | Nullable |
| started_at, completed_at | timestamp | Nullable |
| created_at, updated_at | timestamp | UTC |
| version | int | Optimistic concurrency |

Allowed transitions:

```text
queued -> validating -> validated -> storing -> parsing -> enriching
enriching -> normalizing -> chunking -> embedding -> indexing -> publishing -> completed
any active state -> failed | cancelled | deleting
failed -> queued
completed -> deleting
deleting -> cancelled deletion | completed deletion
```

OCR, visual extraction, and transcription are parallelizable sub-stages under `enriching`, but
run completion requires all required work items.

## Stage Result

| Field | Type | Rules |
|---|---|---|
| id | UUID | Primary key |
| tenant_id, run_id | UUID | Required |
| stage | enum | Explicit stage |
| input_digest | string | Required |
| provider_fingerprint | string | Required for provider stage |
| status | enum | `pending`, `running`, `completed`, `failed` |
| output_ref | JSON | Tenant-safe object/record reference |
| output_count, duration_ms | int | Non-negative |
| attempt_count | int | Non-negative |
| safe_error_code | string | Nullable |
| created_at, updated_at | timestamp | UTC |

Unique key: `(tenant_id,run_id,stage,input_digest,provider_fingerprint)`.

## Canonical Normalized Document

Stored as validated immutable metadata/artifact per run:

| Field | Type | Rules |
|---|---|---|
| schema_version | string | Required |
| tenant_id, document_id, run_id | UUID | Required and consistent |
| source | object | Source ID, object ID, media type, digest |
| blocks | ordered list | Required; order monotonically assigned |
| title | string | Optional normalized title |
| provenance | object | Parser/provider identities and source metadata |

Block fields: stable `block_id`, `kind`, `text`, optional `structure_path`, `reading_order`,
`page`, `slide`, `sheet`, `cell_range`, `bbox`, `image_region`, `track`, `start_ms`, `end_ms`,
`language`, `confidence`, `table` representation, and child `block_id` relationships.
Adapter-specific raw output is not stored in this model.

## Extracted Unit

Stores auditable block metadata and optional safe artifact reference. Fields include `id`,
`tenant_id`, `run_id`, `kind`, stable block ID, source/reference fields, content digest, safe
text/description, location JSON, provider fingerprint, order, and timestamps. Full raw visual
or audio artifacts remain object-store references.

## Parent Chunk

| Field | Type | Rules |
|---|---|---|
| id | UUID | Deterministic stable ID |
| tenant_id, run_id, document_id | UUID | Required |
| stable_key | string | Derived from structure/source identity |
| structure_path | string list | Required when available |
| context_text | text | Bounded section context |
| source_block_ids | string list | Required |
| location | JSON | Page/slide/sheet/timestamp range |
| version | int | Chunking/pipeline version |

## Child Chunk

| Field | Type | Rules |
|---|---|---|
| id | UUID | Deterministic stable ID |
| tenant_id, run_id, document_id, parent_id | UUID | Required |
| stable_key, content_digest | string | Required |
| text | text | Bounded searchable content |
| context_summary | text | Short parent context |
| source_block_ids | string list | Required |
| location | JSON | Exact available references |
| permissions | object | Tenant and document scope |
| embedding_provider_fingerprint | string | Required before indexing |
| created_at | timestamp | UTC |

Unique key: `(tenant_id,run_id,id)`. Parent-child relationships are immutable per run.

## Publication

| Field | Type | Rules |
|---|---|---|
| id | UUID | Primary key/publication namespace |
| tenant_id, document_id, run_id | UUID | Required |
| pipeline_version_id | UUID | Required |
| qdrant_collection | string | Required |
| expected/actual_point_count | int | Must match before publication |
| state | enum | `staging`, `published`, `superseded`, `rollback`, `deleted` |
| completeness_manifest_digest | string | Required before publish |
| published_at, superseded_at | timestamp | Nullable |

`Document.current_publication_id` is the only retrieval visibility switch.

## Deletion Workflow

Fields: workflow ID, tenant/document IDs, triggering run/user, state, requested/completed
timestamps, and safe audit fields. Per-layer deletion rows cover `publication`, `qdrant`,
`chunks`, `extracted_units`, `normalized_artifacts`, `source_object`, and `metadata`. A layer
has pending/running/completed/failed state, attempts, safe error, and completion time.

## Qdrant payload

Required payload keys:

```text
tenant_id, document_id, publication_id, run_id, chunk_id, parent_id,
source_object_id, stable_source_ref, permission_key, allowed_principal_ids or ACL version,
location, pipeline_version_fingerprint, embedding_provider_fingerprint
```

Payload values never contain object credentials or unrestricted source content. Collection
indexes include tenant, document, publication, permission, and source selectors required by
future retrieval filtering.
