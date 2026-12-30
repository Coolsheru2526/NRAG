import hashlib
from uuid import UUID


def stable_id(kind: str, *parts: str | UUID | int) -> str:
    value = "|".join(str(part) for part in (kind, *parts))
    return f"{kind}_{hashlib.sha256(value.encode()).hexdigest()[:24]}"


def content_hash(content: str) -> str:
    return hashlib.sha256(content.encode()).hexdigest()
