# Quickstart: NRAG1 POC Validation

## Prerequisites

- Python 3.12+, current Node.js LTS, Docker Compose
- Local or compatible configured providers for generation, embedding, VLM, transcription,
  OCR, and reranking
- No production credentials
- Versioned POC fixture/evaluation dataset

## 1. Configure

```powershell
Copy-Item .env.example .env
```

Set placeholders for PostgreSQL, Redis, MinIO, Qdrant, Neo4j, session, CORS, providers, models,
limits, and POC profile. Never commit `.env`.

## 2. Start data services

```powershell
docker compose up -d postgres redis minio qdrant neo4j
docker compose ps
```

Expected: all five dependencies become healthy.

## 3. Migrate and initialize

From `apps\backend`:

```powershell
uv sync
uv run alembic upgrade head
uv run python -m nexus.platform.initialize_stores
```

Expected: PostgreSQL schema, Qdrant document/memory collections/indexes, Neo4j constraints,
and MinIO buckets are versioned and repeatable.

## 4. Start API, worker, and frontend

Backend:

```powershell
uv run uvicorn nexus.main:app --reload
```

Worker:

```powershell
uv run celery -A nexus.platform.celery_app worker --loglevel=INFO
```

Frontend from `apps\frontend`:

```powershell
npm install
npm run dev
```

Expected: protected pages redirect to sign-in until an opaque secure session is created.

## 5. Validate ingestion

Upload one fixture each: PDF, scanned page, DOCX/PPTX/XLSX/CSV/HTML where supported, PNG/JPG,
short audio, and short video.

Expected: safe validation, durable object, visible stage progress, canonical blocks, parent and
child chunks, provider provenance, staged vectors, and one atomic publication. Repeat one
upload with the same idempotency key and verify no duplicate publication.

## 6. Validate retrieval

Run exact-term, paraphrase, multimodal-location, duplicate, and multi-hop queries against:

1. Dense only
2. Sparse only
3. Hybrid RRF
4. Hybrid + HyDE
5. Hybrid + query expansion
6. Hybrid + graph
7. Hybrid + graph + BGE reranking

Expected: same owner filter for every signal, 8-12 final passages, no generated evidence, graph
facts resolve to source chunks, and retrievable provenance includes available locations.

## 7. Validate agent

Test:

- Answerable query
- Weak first retrieval improving after one rewrite
- Weak evidence after two rewrites
- Grounding failure
- Invalid/stale citation
- Provider failure and degraded fallback

Expected: at most two retrieval refinements, at most one answer-only regeneration, valid
citations only, no loops, and insufficient-evidence output for exhausted/unsupported cases.

## 8. Validate memory

Opt in, save a stable preference/project context, ask a related follow-up, review/correct, expire,
and delete it.

Expected: memory is owner-scoped, separate from evidence, absent from citations, and removed
from PostgreSQL, Qdrant, cache, and eligible checkpoint/summary state.

## 9. Validate isolation and deletion

Create a secondary test owner and attempt ID/path/filter forgery across sources, jobs, chunks,
graph, memory, conversations, and runs.

Then delete a fully processed source while injecting a failure into one deletion layer and
retry. Expected: no cross-owner disclosure or mutation; retrieval visibility stops first; all
remaining source/vector/graph/chunk/artifact layers complete idempotently.

## 10. Run tests and evaluation

Backend:

```powershell
uv run pytest
uv run pytest tests\security tests\graph tests\agent tests\evaluation
uv run alembic check
uv run ruff check
```

Frontend:

```powershell
npm run lint
npm run typecheck
npm test
npm run test:e2e
```

Expected: modality, owner isolation, publication, deletion, RRF, graph support, retry-limit,
grounding, citation, memory-separation, latency, token, and cost checks pass.

## 11. Shutdown and reset

```powershell
docker compose down
```

Use the documented reset command only for intentionally disposable local data. The reset
workflow removes PostgreSQL, Redis, MinIO, Qdrant, Neo4j, and checkpoint test state consistently.
