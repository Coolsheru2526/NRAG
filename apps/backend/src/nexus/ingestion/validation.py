import mimetypes
from pathlib import Path

from fastapi import HTTPException, status

from nexus.platform.config import get_settings

ALLOWED_EXTENSIONS = {
    ".txt",
    ".md",
    ".pdf",
    ".docx",
    ".pptx",
    ".xlsx",
    ".csv",
    ".html",
    ".htm",
    ".png",
    ".jpg",
    ".jpeg",
    ".wav",
    ".mp3",
    ".m4a",
    ".mp4",
}

EXECUTABLE_EXTENSIONS = {".exe", ".bat", ".cmd", ".ps1", ".sh", ".js", ".jar"}


def validate_upload(filename: str, declared: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix in EXECUTABLE_EXTENSIONS or suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)
    if not content:
        raise HTTPException(status_code=422, detail="empty file")
    if len(content) > get_settings().upload_max_bytes:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE)
    expected = mimetypes.guess_type(filename)[0]
    if expected and declared and expected.split("/", 1)[0] != declared.split("/", 1)[0]:
        if not (expected == "text/csv" and declared == "text/plain"):
            raise HTTPException(status_code=415, detail="file type mismatch")
    if content[:4] == b"MZ\x90\x00" or b"<script" in content[:4096].lower():
        raise HTTPException(status_code=422, detail="unsafe content")
    return declared or expected or "application/octet-stream"
