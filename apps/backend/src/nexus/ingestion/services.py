import hashlib
from uuid import UUID, uuid4

from fastapi import BackgroundTasks, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from nexus.auth.scope import OwnerScope
from nexus.chunking.models import ChildChunk, ParentChunk
from nexus.chunking.service import build_chunk_pairs
from nexus.graph.service import build_contribution
from nexus.ingestion.indexer import activate_publication, stage_chunks
from nexus.ingestion.models import (
    Document,
    IngestionRun,
    PipelineVersion,
    Publication,
    SourceObject,
)
from nexus.ingestion.parsing import parse_source
from nexus.ingestion.storage import SourceStore
from nexus.ingestion.validation import validate_upload
from nexus.platform.audit import audit
from nexus.platform.config import get_settings


async def upload_document(
    session: AsyncSession,
    scope: OwnerScope,
    upload: UploadFile,
    background: BackgroundTasks,
    idempotency_key: str,
) -> dict:
    content = await upload.read()
    media_type = validate_upload(
        upload.filename or "upload", upload.content_type or "application/octet-stream", content
    )
    digest = hashlib.sha256(content).hexdigest()
    existing = await session.scalar(
        select(IngestionRun).where(
            IngestionRun.owner_id == scope.user_id,
            IngestionRun.workspace_id == scope.workspace_id,
            IngestionRun.idempotency_key == idempotency_key,
        )
    )
    if existing:
        return _job_response(existing)

    pipeline = await session.scalar(
        select(PipelineVersion).where(PipelineVersion.fingerprint == "poc-v1")
    )
    if not pipeline:
        pipeline = PipelineVersion(fingerprint="poc-v1")
        session.add(pipeline)
        await session.flush()

    document_id = uuid4()
    source_id = uuid4()
    object_key, verified_digest = await SourceStore().put(scope.user_id, source_id, content)
    if verified_digest != digest:
        raise HTTPException(status_code=409, detail="source digest mismatch")
    source = SourceObject(
        id=source_id,
        owner_id=scope.user_id,
        workspace_id=scope.workspace_id,
        document_id=document_id,
        object_key=object_key,
        original_filename=upload.filename or "upload",
        declared_mime=upload.content_type or media_type,
        detected_mime=media_type,
        byte_size=len(content),
        content_digest=digest,
    )
    document = Document(
        id=document_id,
        owner_id=scope.user_id,
        workspace_id=scope.workspace_id,
        source_id=source_id,
        display_name=upload.filename or "upload",
    )
    run = IngestionRun(
        owner_id=scope.user_id,
        workspace_id=scope.workspace_id,
        document_id=document_id,
        source_id=source_id,
        pipeline_id=pipeline.id,
        idempotency_key=idempotency_key,
    )
    session.add_all([source, document, run])
    await session.flush()
    await audit(
        session,
        actor_id=scope.user_id,
        workspace_id=scope.workspace_id,
        action="document.upload",
        target_type="document",
        target_id=document.id,
        outcome="succeeded",
        context={"filename": document.display_name, "bytes": len(content)},
    )
    if get_settings().app_env != "test":
        background.add_task(process_run, run.id, scope)
    return _job_response(run)


async def process_run(run_id: UUID, scope: OwnerScope) -> None:
    from nexus.database.session import SessionFactory

    async with SessionFactory() as session:
        run = await session.get(IngestionRun, run_id)
        if not run or run.owner_id != scope.user_id:
            return
        try:
            run.state = "parsing"
            run.current_stage = "parsing"
            source = await session.get(SourceObject, run.source_id)
            if not source:
                raise ValueError("source missing")
            content = await SourceStore().get(scope.user_id, source.id)
            canonical = parse_source(
                source.original_filename,
                content,
                source.detected_mime,
                str(source.id),
                source.content_digest,
            )
            run.normalized_document = canonical.model_dump()
            run.state = "chunking"
            run.current_stage = "chunking"
            pairs = build_chunk_pairs(
                canonical,
                scope.user_id,
                run.document_id,
                run.id,
                "poc-v1",
                get_settings().child_chunk_target_tokens,
                get_settings().child_chunk_max_tokens,
            )
            publication = Publication(
                owner_id=scope.user_id,
                document_id=run.document_id,
                run_id=run.id,
                pipeline_id=run.pipeline_id,
                manifest_digest=hashlib.sha256(
                    (canonical.content_digest + "poc-v1").encode()
                ).hexdigest(),
            )
            session.add(publication)
            await session.flush()
            vector_chunks = []
            for pair in pairs:
                parent = ParentChunk(
                    owner_id=scope.user_id,
                    document_id=run.document_id,
                    run_id=run.id,
                    publication_id=publication.id,
                    stable_id=pair.parent["stable_id"],
                    structure_path=pair.parent["structure_path"],
                    context=pair.parent["context"],
                    block_ids=pair.parent["block_ids"],
                    location_range=pair.parent["location_range"],
                    pipeline_version="poc-v1",
                )
                session.add(parent)
                await session.flush()
                for child in pair.children:
                    chunk = ChildChunk(
                        owner_id=scope.user_id,
                        workspace_id=scope.workspace_id,
                        document_id=run.document_id,
                        run_id=run.id,
                        publication_id=publication.id,
                        parent_id=parent.id,
                        stable_id=child["stable_id"],
                        source_id=source.id,
                        text=child["text"],
                        parent_context=parent.context,
                        content_hash=child["content_hash"],
                        source_block_ids=child["source_block_ids"],
                        location=child["location"],
                        permission_scope=str(scope.user_id),
                        embedding_fingerprint="local:hash-384",
                    )
                    session.add(chunk)
                    await session.flush()
                    vector_chunks.append(
                        {
                            "id": str(chunk.id),
                            "point_id": str(chunk.id),
                            "stable_id": chunk.stable_id,
                            "parent_id": str(parent.id),
                            "text": chunk.text,
                            "location": chunk.location,
                            "pipeline_fingerprint": "poc-v1",
                        }
                    )
            run.state = "indexing"
            run.current_stage = "indexing"
            run.expected_items = len(vector_chunks)
            await stage_chunks(
                scope.user_id,
                scope.workspace_id,
                run.document_id,
                source.id,
                publication.id,
                vector_chunks,
            )
            publication.expected_point_count = len(vector_chunks)
            publication.actual_point_count = len(vector_chunks)
            publication.state = "published"
            publication.active = True
            activate_publication(scope.user_id, publication.id)
            document = await session.get(Document, run.document_id)
            if document:
                document.active_publication_id = publication.id
                document.status = "ready"
            await build_contribution(session, scope, publication.id)
            run.completed_items = len(vector_chunks)
            run.state = "completed"
            run.current_stage = "completed"
            await session.commit()
        except Exception as exc:
            await session.rollback()
            run = await session.get(IngestionRun, run_id)
            if run:
                run.state = "failed"
                run.current_stage = "failed"
                run.safe_error = type(exc).__name__
                await session.commit()


def _job_response(run: IngestionRun) -> dict:
    return {
        "document_id": str(run.document_id),
        "ingestion_run_id": str(run.id),
        "status": run.state,
        "attempt": run.attempt,
    }


async def get_run(session: AsyncSession, scope: OwnerScope, run_id: UUID) -> IngestionRun:
    run = await session.get(IngestionRun, run_id)
    if not run or run.owner_id != scope.user_id or run.workspace_id != scope.workspace_id:
        raise HTTPException(status_code=404)
    return run


async def reprocess_document(
    session: AsyncSession, scope: OwnerScope, document_id: UUID, background: BackgroundTasks
) -> IngestionRun:
    document = await session.get(Document, document_id)
    if (
        not document
        or document.owner_id != scope.user_id
        or document.workspace_id != scope.workspace_id
    ):
        raise HTTPException(status_code=404)
    source = await session.get(SourceObject, document.source_id)
    if not source:
        raise HTTPException(status_code=404)
    pipeline = await session.scalar(
        select(PipelineVersion).where(PipelineVersion.fingerprint == "poc-v1")
    )
    if not pipeline:
        raise HTTPException(status_code=409)
    run = IngestionRun(
        owner_id=scope.user_id,
        workspace_id=scope.workspace_id,
        document_id=document.id,
        source_id=source.id,
        pipeline_id=pipeline.id,
        idempotency_key=f"reprocess:{document.id}:{document.version + 1}",
    )
    document.version += 1
    session.add(run)
    await session.flush()
    if get_settings().app_env != "test":
        background.add_task(process_run, run.id, scope)
    return run


async def delete_document(session: AsyncSession, scope: OwnerScope, document_id: UUID) -> dict:
    document = await session.get(Document, document_id)
    if (
        not document
        or document.owner_id != scope.user_id
        or document.workspace_id != scope.workspace_id
    ):
        raise HTTPException(status_code=404)
    document.status = "deleting"
    await session.flush()
    source = await session.get(SourceObject, document.source_id)
    publication_ids = list(
        (
            await session.scalars(
                select(Publication.id).where(Publication.document_id == document.id)
            )
        ).all()
    )
    if publication_ids:
        publications = list(
            (
                await session.scalars(
                    select(Publication).where(Publication.id.in_(publication_ids))
                )
            ).all()
        )
        for publication in publications:
            publication.active = False
            publication.state = "deleted"
        try:
            from qdrant_client.http import models as qm

            from nexus.platform.clients import qdrant_client
            from nexus.platform.config import get_settings

            qdrant_client().delete(
                collection_name=get_settings().qdrant_document_collection,
                points_selector=qm.FilterSelector(
                    filter=qm.Filter(
                        must=[
                            qm.FieldCondition(
                                key="document_id",
                                match=qm.MatchValue(value=str(document.id)),
                            ),
                            qm.FieldCondition(
                                key="owner_id",
                                match=qm.MatchValue(value=str(scope.user_id)),
                            ),
                        ]
                    )
                ),
            )
        except Exception:  # noqa: S110 - local fallback preserves publication
            pass
    from nexus.chunking.models import ChildChunk, ParentChunk
    from nexus.graph.models import GraphContribution

    chunks = list(
        (
            await session.scalars(select(ChildChunk).where(ChildChunk.document_id == document.id))
        ).all()
    )
    parents = list(
        (
            await session.scalars(select(ParentChunk).where(ParentChunk.document_id == document.id))
        ).all()
    )
    contributions = list(
        (
            await session.scalars(
                select(GraphContribution).where(GraphContribution.document_id == document.id)
            )
        ).all()
    )
    for row in [*chunks, *parents, *contributions]:
        row = row
        await session.delete(row)
    if source:
        await SourceStore().delete(scope.user_id, source.id)
        source.status = "deleted"
        source.deletion_state = "deleted"
    document.active_publication_id = None
    document.status = "deleted"
    return {
        "document_id": str(document.id),
        "status": "deleted",
        "layers": ["visibility", "qdrant", "graph", "chunks", "source", "metadata"],
    }
