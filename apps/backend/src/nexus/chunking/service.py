from dataclasses import dataclass
from uuid import UUID

from nexus.chunking.identifiers import content_hash, stable_id
from nexus.ingestion.schemas import CanonicalDocument


@dataclass(slots=True)
class ChunkPair:
    parent: dict
    children: list[dict]


def build_chunk_pairs(
    canonical: CanonicalDocument,
    owner_id: UUID,
    document_id: UUID,
    run_id: UUID,
    pipeline_fingerprint: str,
    target_tokens: int = 700,
    maximum_tokens: int = 1_200,
) -> list[ChunkPair]:
    grouped: list[list[int]] = []
    current: list[int] = []
    current_size = 0
    for index, block in enumerate(canonical.blocks):
        size = max(1, len(block.text.split()))
        if block.kind == "heading" and current:
            grouped.append(current)
            current = []
            current_size = 0
        if current and current_size + size > maximum_tokens:
            grouped.append(current)
            current = []
            current_size = 0
        current.append(index)
        current_size += size
        if current_size >= target_tokens and block.kind not in {"table", "code_like"}:
            grouped.append(current)
            current = []
            current_size = 0
    if current:
        grouped.append(current)

    pairs = []
    for section_index, indices in enumerate(grouped):
        blocks = [canonical.blocks[index] for index in indices]
        parent_text = "\n".join(block.text for block in blocks)
        path = blocks[0].structure_path or [f"section-{section_index + 1}"]
        parent_id = stable_id(
            "parent", owner_id, document_id, pipeline_fingerprint, parent_text[:200]
        )
        parent = {
            "stable_id": parent_id,
            "structure_path": path,
            "context": parent_text[:10_000],
            "block_ids": [block.stable_id for block in blocks],
            "location_range": blocks[0].location.model_dump(),
        }
        children = _children(blocks, parent_id, owner_id, document_id, pipeline_fingerprint)
        pairs.append(ChunkPair(parent=parent, children=children))
    return pairs


def _children(blocks: list, parent_id: str, owner_id: UUID, document_id: UUID, fingerprint: str):
    result = []
    for block in blocks:
        text = block.text
        pieces = (
            [text]
            if block.kind in {"table", "code_like"} or len(text.split()) <= 700
            else [
                " ".join(text.split()[offset : offset + 700])
                for offset in range(0, len(text.split()), 650)
            ]
        )
        for part_index, piece in enumerate(pieces):
            cid = stable_id(
                "child", owner_id, document_id, fingerprint, block.stable_id, part_index, piece
            )
            result.append(
                {
                    "stable_id": cid,
                    "parent_stable_id": parent_id,
                    "text": piece,
                    "content_hash": content_hash(piece),
                    "source_block_ids": [block.stable_id],
                    "location": block.location.model_dump(),
                }
            )
    return result
