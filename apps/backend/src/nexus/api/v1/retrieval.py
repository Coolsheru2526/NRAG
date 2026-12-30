from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from nexus.api.dependencies.auth import get_principal
from nexus.auth.scope import OwnerScope
from nexus.database.session import get_session
from nexus.platform.observability import request_id_var
from nexus.retrieval.service import retrieve

router = APIRouter(prefix="/retrieval", tags=["retrieval"])


class RetrievalRequest(BaseModel):
    query: str


@router.post("/search")
async def search(
    payload: RetrievalRequest,
    scope: Annotated[OwnerScope, Depends(get_principal)],
    session: AsyncSession = Depends(get_session),
) -> dict:
    result = await retrieve(session, scope, payload.query)
    return {
        "data": result.model_dump(),
        "meta": {"request_id": request_id_var.get(), "version": "v1"},
    }
