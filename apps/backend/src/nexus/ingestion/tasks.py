import asyncio
from uuid import UUID

from nexus.auth.scope import OwnerScope
from nexus.ingestion.services import process_run
from nexus.platform.celery_app import celery_app


@celery_app.task(bind=True, max_retries=3, name="nrag1.ingestion.process")
def process_ingestion(self, run_id: str, owner_id: str, workspace_id: str) -> dict:
    try:
        asyncio.run(
            process_run(
                UUID(run_id),
                OwnerScope(UUID(owner_id), UUID(workspace_id)),
            )
        )
        return {"run_id": run_id, "status": "accepted"}
    except Exception as exc:
        raise self.retry(exc=exc, countdown=min(60, 2**self.request.retries)) from exc
