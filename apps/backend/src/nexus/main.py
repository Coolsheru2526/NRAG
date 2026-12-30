from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from nexus.api.errors import install_error_handlers
from nexus.api.v1.agent import router as agent_router
from nexus.api.v1.auth import router as auth_router
from nexus.api.v1.documents import router as document_router
from nexus.api.v1.memory import router as memory_router
from nexus.api.v1.retrieval import router as retrieval_router
from nexus.database.base import Base
from nexus.database.session import engine
from nexus.platform.config import get_settings
from nexus.platform.health import readiness
from nexus.platform.observability import new_request_id


@asynccontextmanager
async def lifespan(_: FastAPI):
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


settings = get_settings()
app = FastAPI(title="NRAG1 API", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["*"],
)
install_error_handlers(app)


@app.middleware("http")
async def request_ids(request: Request, call_next):
    new_request_id()
    return await call_next(request)


@app.get("/api/v1/health/live")
async def live() -> dict:
    return {"data": {"status": "alive"}}


@app.get("/api/v1/health/ready")
async def ready() -> dict:
    checks = await readiness()
    return {"data": {"status": "ready" if all(checks.values()) else "unready", "checks": checks}}


app.include_router(auth_router, prefix="/api/v1")
app.include_router(document_router, prefix="/api/v1")
app.include_router(agent_router, prefix="/api/v1")
app.include_router(memory_router, prefix="/api/v1")
app.include_router(retrieval_router, prefix="/api/v1")
