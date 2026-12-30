from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from nexus.api.dependencies.auth import get_principal, verify_csrf
from nexus.auth.scope import OwnerScope
from nexus.database.session import get_session
from nexus.memory.models import StructuredMemory
from nexus.memory.semantic import synchronize
from nexus.memory.service import create_memory, ensure_policy_consent
from nexus.platform.observability import request_id_var

router = APIRouter(prefix="/memory", tags=["memory"])


class ConsentRequest(BaseModel):
    granted: bool
    categories: list[str] = ["preference", "project"]


class MemoryCreate(BaseModel):
    category: str
    content: str
    source_reference: str = "user"


@router.get("")
async def list_memory(
    scope: Annotated[OwnerScope, Depends(get_principal)],
    session: AsyncSession = Depends(get_session),
) -> dict:
    rows = (
        await session.scalars(
            select(StructuredMemory).where(
                StructuredMemory.owner_id == scope.user_id,
                StructuredMemory.workspace_id == scope.workspace_id,
                StructuredMemory.status == "active",
            )
        )
    ).all()
    return {
        "data": [
            {
                "id": str(row.id),
                "category": row.category,
                "content": row.content,
                "status": row.status,
                "created_at": row.created_at.isoformat(),
                "updated_at": row.updated_at.isoformat(),
                "expires_at": row.expires_at.isoformat() if row.expires_at else None,
            }
            for row in rows
        ],
        "meta": {"request_id": request_id_var.get(), "version": "v1"},
    }


@router.put("/consent", dependencies=[Depends(verify_csrf)])
async def update_consent(
    payload: ConsentRequest,
    scope: Annotated[OwnerScope, Depends(get_principal)],
    session: AsyncSession = Depends(get_session),
) -> dict:
    policy, consent = await ensure_policy_consent(session, scope)
    consent.state = "granted" if payload.granted else "revoked"
    consent.categories = payload.categories if payload.granted else []
    consent.version += 1
    if not payload.granted:
        rows = (
            await session.scalars(
                select(StructuredMemory).where(
                    StructuredMemory.owner_id == scope.user_id,
                    StructuredMemory.status == "active",
                )
            )
        ).all()
        for row in rows:
            row.status = "deleting"
    return {"data": {"state": consent.state}, "meta": {"request_id": request_id_var.get()}}


@router.post("", dependencies=[Depends(verify_csrf)])
async def add_memory(
    payload: MemoryCreate,
    scope: Annotated[OwnerScope, Depends(get_principal)],
    session: AsyncSession = Depends(get_session),
) -> dict:
    try:
        memory = await create_memory(
            session,
            scope,
            payload.category,
            payload.content,
            payload.source_reference,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422) from exc
    await session.flush()
    await synchronize(memory)
    return {
        "data": {"id": str(memory.id), "status": memory.status},
        "meta": {"request_id": request_id_var.get()},
    }


@router.delete("/{memory_id}", dependencies=[Depends(verify_csrf)])
async def delete_memory(
    memory_id: str,
    scope: Annotated[OwnerScope, Depends(get_principal)],
    session: AsyncSession = Depends(get_session),
) -> dict:
    memory = await session.get(StructuredMemory, memory_id)
    if not memory or memory.owner_id != scope.user_id or memory.workspace_id != scope.workspace_id:
        raise HTTPException(status_code=404)
    memory.status = "deleted"
    return {
        "data": {"id": memory_id, "status": "deleted"},
        "meta": {"request_id": request_id_var.get()},
    }
