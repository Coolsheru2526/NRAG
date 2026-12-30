from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from nexus.platform.observability import request_id_var


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(HTTPException)
    async def http_error(_: Request, exc: HTTPException) -> JSONResponse:
        safe_messages = {
            401: "Authentication required",
            403: "Access denied",
            404: "Resource not found",
            409: "Conflicting state",
            413: "File is too large",
            415: "Unsupported file type",
            422: "Invalid request",
            429: "Rate limit exceeded",
            503: "Dependency unavailable",
        }
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": f"HTTP_{exc.status_code}",
                    "message": safe_messages.get(exc.status_code, "Request failed"),
                    "details": [],
                    "trace_id": request_id_var.get(),
                }
            },
        )
