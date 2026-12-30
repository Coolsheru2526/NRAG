from typing import Any

from pydantic import BaseModel, Field


class Meta(BaseModel):
    request_id: str
    version: str = "v1"


class Envelope[T](BaseModel):
    data: T
    meta: Meta


class PageMeta(Meta):
    pagination: dict[str, int]


class ErrorBody(BaseModel):
    code: str
    message: str
    trace_id: str
    details: list[Any] = Field(default_factory=list)


class ErrorEnvelope(BaseModel):
    error: ErrorBody
