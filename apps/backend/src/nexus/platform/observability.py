import contextvars
import re
from dataclasses import dataclass, field
from time import perf_counter
from uuid import uuid4

request_id_var: contextvars.ContextVar[str] = contextvars.ContextVar("request_id", default="")
_sensitive = re.compile(r"(password|secret|token|authorization|api[_-]?key)", re.I)


def new_request_id() -> str:
    value = str(uuid4())
    request_id_var.set(value)
    return value


def redact(value: object) -> object:
    if isinstance(value, dict):
        return {
            key: "***" if _sensitive.search(str(key)) else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


@dataclass(slots=True)
class TraceEvent:
    node: str
    status: str
    duration_ms: int = 0
    details: dict = field(default_factory=dict)


class Timer:
    def __init__(self) -> None:
        self.started = perf_counter()

    def elapsed_ms(self) -> int:
        return round((perf_counter() - self.started) * 1000)
