import hashlib
from pathlib import Path
from uuid import UUID

from nexus.platform.config import get_settings


class SourceStore:
    def __init__(self) -> None:
        self.local_root = Path(".data") / "sources"
        self.local_root.mkdir(parents=True, exist_ok=True)

    async def put(self, owner_id: UUID, source_id: UUID, content: bytes) -> tuple[str, str]:
        settings = get_settings()
        key = f"{owner_id}/{source_id}"
        if settings.minio_endpoint:
            try:
                import io

                from nexus.platform.clients import minio_client

                client = minio_client()
                if not client.bucket_exists(settings.minio_bucket):
                    client.make_bucket(settings.minio_bucket)
                client.put_object(
                    settings.minio_bucket,
                    key,
                    io.BytesIO(content),
                    length=len(content),
                    content_type="application/octet-stream",
                )
                return key, hashlib.sha256(content).hexdigest()
            except Exception:  # noqa: S110 - local source store is the POC fallback
                pass
        path = self.local_root / str(owner_id) / str(source_id)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return key, hashlib.sha256(content).hexdigest()

    async def get(self, owner_id: UUID, source_id: UUID) -> bytes:
        settings = get_settings()
        key = f"{owner_id}/{source_id}"
        try:
            from nexus.platform.clients import minio_client

            response = minio_client().get_object(settings.minio_bucket, key)
            try:
                return response.read()
            finally:
                response.close()
                response.release_conn()
        except Exception as exc:
            path = self.local_root / str(owner_id) / str(source_id)
            if not path.exists():
                raise FileNotFoundError(key) from exc
            return path.read_bytes()

    async def delete(self, owner_id: UUID, source_id: UUID) -> None:
        settings = get_settings()
        key = f"{owner_id}/{source_id}"
        try:
            from nexus.platform.clients import minio_client

            minio_client().remove_object(settings.minio_bucket, key)
        except Exception:  # noqa: S110 - deleting local copy still completes the workflow
            pass
        path = self.local_root / str(owner_id) / str(source_id)
        if path.exists():
            path.unlink()
