import secrets
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from nexus.api.dependencies.auth import get_principal, get_session_store
from nexus.auth.scope import OwnerScope
from nexus.auth.service import authenticate, ensure_owner
from nexus.auth.sessions import create_session
from nexus.database.session import get_session
from nexus.platform.config import get_settings
from nexus.platform.observability import request_id_var
from nexus.platform.redis import SessionStore

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    email: str
    password: str


@router.post("/login")
async def login(
    payload: LoginRequest,
    response: Response,
    session: AsyncSession = Depends(get_session),
    store: SessionStore = Depends(get_session_store),
) -> dict:
    settings = get_settings()
    try:
        user, workspace = await authenticate(session, payload.email, payload.password)
    except ValueError:
        # A local POC creates its configured owner on first sign-in only.
        if payload.email.lower() != settings.owner_email.lower():
            raise
        try:
            user, workspace = await ensure_owner(
                session, settings.owner_email, settings.owner_password
            )
            if payload.password != settings.owner_password:
                raise ValueError("invalid credentials")
        except ValueError as exc:
            raise HTTPException(status_code=401) from exc
    created = await create_session(store, user.id, workspace.id, settings.session_ttl_seconds)
    csrf = secrets.token_urlsafe(24)
    response.set_cookie(
        settings.session_cookie_name,
        created.token,
        max_age=settings.session_ttl_seconds,
        httponly=True,
        secure=False,
        samesite="lax",
    )
    response.set_cookie("nrag1_csrf", csrf, max_age=settings.session_ttl_seconds, samesite="lax")
    return {
        "data": {
            "user": {"id": str(user.id), "email": user.email, "display_name": user.display_name},
            "workspace": {"id": str(workspace.id), "name": workspace.name},
            "csrf_token": csrf,
        },
        "meta": {"request_id": request_id_var.get(), "version": "v1"},
    }


@router.post("/logout")
async def logout(
    request: Request,
    response: Response,
    store: SessionStore = Depends(get_session_store),
) -> dict:
    token = request.cookies.get(get_settings().session_cookie_name)
    if token:
        await store.revoke(token)
    response.delete_cookie(get_settings().session_cookie_name)
    response.delete_cookie("nrag1_csrf")
    return {"data": {"status": "signed_out"}, "meta": {"request_id": request_id_var.get()}}


@router.get("/session")
async def session(
    scope: Annotated[OwnerScope, Depends(get_principal)],
) -> dict:
    return {
        "data": {
            "user_id": str(scope.user_id),
            "workspace_id": str(scope.workspace_id),
        },
        "meta": {"request_id": request_id_var.get(), "version": "v1"},
    }
