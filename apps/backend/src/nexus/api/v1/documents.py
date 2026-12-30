from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, File, Header, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from nexus.api.dependencies.auth import get_principal, verify_csrf
from nexus.auth.scope import OwnerScope
from nexus.database.session import get_session
from nexus.ingestion.models import Document
from nexus.ingestion.services import delete_document, get_run, reprocess_document, upload_document
from nexus.platform.observability import request_id_var

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", dependencies=[Depends(verify_csrf)])
async def upload(
    background: BackgroundTasks,
    file: Annotated[UploadFile, File()],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    scope: Annotated[OwnerScope, Depends(get_principal)],
    session: AsyncSession = Depends(get_session),
) -> dict:
    data = await upload_document(session, scope, file, background, idempotency_key)
    return {"data": data, "meta": {"request_id": request_id_var.get(), "version": "v1"}}


@router.get("")
async def list_documents(
    scope: Annotated[OwnerScope, Depends(get_principal)],
    session: AsyncSession = Depends(get_session),
) -> dict:
    documents = (
        await session.scalars(
            select(Document).where(
                Document.owner_id == scope.user_id,
                Document.workspace_id == scope.workspace_id,
            )
        )
    ).all()
    return {
        "data": [
            {
                "id": str(document.id),
                "display_name": document.display_name,
                "status": document.status,
                "created_at": document.created_at.isoformat(),
                "active_publication_id": str(document.active_publication_id)
                if document.active_publication_id
                else None,
            }
            for document in documents
        ],
        "meta": {"request_id": request_id_var.get(), "version": "v1"},
    }


@router.get("/runs/{run_id}")
async def run_status(
    run_id: UUID,
    scope: Annotated[OwnerScope, Depends(get_principal)],
    session: AsyncSession = Depends(get_session),
) -> dict:
    run = await get_run(session, scope, run_id)
    return {
        "data": {
            "id": str(run.id),
            "document_id": str(run.document_id),
            "status": run.state,
            "stage": run.current_stage,
            "attempt": run.attempt,
            "completed_items": run.completed_items,
            "expected_items": run.expected_items,
            "safe_error": run.safe_error,
        },
        "meta": {"request_id": request_id_var.get(), "version": "v1"},
    }


@router.post("/{document_id}/reprocess", dependencies=[Depends(verify_csrf)])
async def reprocess(
    document_id: UUID,
    background: BackgroundTasks,
    scope: Annotated[OwnerScope, Depends(get_principal)],
    session: AsyncSession = Depends(get_session),
) -> dict:
    run = await reprocess_document(session, scope, document_id, background)
    return {
        "data": {"run_id": str(run.id), "status": run.state},
        "meta": {"request_id": request_id_var.get()},
    }


@router.post("/{document_id}/delete", dependencies=[Depends(verify_csrf)])
async def remove(
    document_id: UUID,
    scope: Annotated[OwnerScope, Depends(get_principal)],
    session: AsyncSession = Depends(get_session),
) -> dict:
    result = await delete_document(session, scope, document_id)
    return {"data": result, "meta": {"request_id": request_id_var.get()}}
