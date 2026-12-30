from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from nexus.auth.models import User, Workspace
from nexus.auth.passwords import hash_password, verify_password


async def ensure_owner(session: AsyncSession, email: str, password: str) -> tuple[User, Workspace]:
    user = await session.scalar(select(User).where(User.email == email.lower()))
    if user:
        if not user.active or not verify_password(user.password_hash, password):
            raise ValueError("invalid credentials")
        workspace = await session.scalar(select(Workspace).where(Workspace.owner_id == user.id))
        if not workspace:
            raise ValueError("workspace missing")
        return user, workspace

    user = User(
        email=email.lower(),
        password_hash=hash_password(password),
        display_name=email.split("@", 1)[0],
    )
    session.add(user)
    await session.flush()
    workspace = Workspace(owner_id=user.id, name=f"{user.display_name}'s workspace")
    session.add(workspace)
    await session.flush()
    return user, workspace


async def authenticate(session: AsyncSession, email: str, password: str) -> tuple[User, Workspace]:
    normalized = email.strip().lower()
    user = await session.scalar(select(User).where(User.email == normalized))
    if not user or not user.active or not verify_password(user.password_hash, password):
        raise ValueError("invalid credentials")
    workspace = await session.scalar(select(Workspace).where(Workspace.owner_id == user.id))
    if not workspace:
        raise ValueError("invalid credentials")
    return user, workspace
