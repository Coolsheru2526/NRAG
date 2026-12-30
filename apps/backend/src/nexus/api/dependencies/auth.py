import secrets
from typing import Annotated
from uuid import UUID

from fastapi import Cookie, Depends, Header, HTTPException, Request, status

from nexus.auth.scope import OwnerScope
from nexus.platform.config import get_settings
from nexus.platform.redis import SessionStore


async def get_session_store(request: Request) -> SessionStore:
    store = getattr(request.app.state, "session_store", None)
    if store is None:
        store = SessionStore()
        request.app.state.session_store = store
    return store


async def get_principal(
    request: Request,
    token: Annotated[str | None, Cookie(alias=get_settings().session_cookie_name)] = None,
    store: SessionStore = Depends(get_session_store),
) -> OwnerScope:
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="unauthorized")
    try:
        session = await store.get(token)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="session unavailable"
        ) from exc
    if not session:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="unauthorized")
    return OwnerScope(UUID(session.user_id), UUID(session.workspace_id))


async def verify_csrf(
    request: Request, x_csrf_token: Annotated[str | None, Header()] = None
) -> None:
    if not request.cookies.get(get_settings().session_cookie_name):
        return
    expected = request.cookies.get("nrag1_csrf")
    if not expected or not x_csrf_token or not secrets.compare_digest(expected, x_csrf_token):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="csrf required")
