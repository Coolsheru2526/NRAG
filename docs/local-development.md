# NRAG1 Local Development

## Prerequisites

Python 3.12+, Node LTS, and Docker Compose. The current POC can run its backend tests without
external providers; provider-backed modality work needs the services configured in `.env`.

## Start dependencies

```powershell
Copy-Item .env.example .env
docker compose up -d postgres redis minio qdrant neo4j
```

## Backend

```powershell
Set-Location apps\backend
python -m pip install -e ".[dev]"
python -m alembic upgrade head
python -m nexus.platform.initialize_stores
python -m uvicorn nexus.main:app --reload
```

In a second terminal:

```powershell
Set-Location apps\backend
python -m celery -A nexus.platform.celery_app worker --loglevel=INFO
```

## Frontend

```powershell
Set-Location apps\frontend
npm install
npm run dev
```

## Validation

```powershell
Set-Location apps\backend
python -m pytest
python -m ruff check src tests
python -m alembic check
Set-Location ..\frontend
npm run lint
npm run typecheck
npm test
npm run test:e2e
```

## Shutdown and reset

```powershell
docker compose down
# Disposable local reset:
docker compose down -v
Remove-Item apps\backend\nrag1.db -ErrorAction SilentlyContinue
Remove-Item apps\backend\.data -Recurse -Force -ErrorAction SilentlyContinue
```

Use the volume reset only for disposable POC data.
