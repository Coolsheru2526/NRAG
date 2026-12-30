from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from nexus.agent.service import run_agent
from nexus.api.dependencies.auth import get_principal, verify_csrf
from nexus.auth.scope import OwnerScope
from nexus.database.session import get_session
from nexus.platform.observability import request_id_var

router = APIRouter(prefix="/agent", tags=["agent"])


class AgentRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    conversation_id: UUID | None = None
    profile: str = "poc-grounded"


@router.post("/runs", dependencies=[Depends(verify_csrf)])
async def run(
    payload: AgentRequest,
    scope: Annotated[OwnerScope, Depends(get_principal)],
    session: AsyncSession = Depends(get_session),
) -> dict:
    result = await run_agent(session, scope, payload.question, payload.conversation_id)
    return {"data": result, "meta": {"request_id": request_id_var.get(), "version": "v1"}}
