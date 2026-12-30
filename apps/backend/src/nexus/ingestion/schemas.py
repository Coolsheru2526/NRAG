from typing import Literal

from pydantic import BaseModel, Field

BlockKind = Literal[
    "heading",
    "paragraph",
    "list",
    "list_item",
    "table",
    "code_like",
    "image",
    "visual_description",
    "transcript",
    "caption",
    "footnote",
]


class Location(BaseModel):
    page: int | None = None
    slide: int | None = None
    sheet: str | None = None
    cell_range: str | None = None
    bbox: list[float] | None = None
    image_region: str | None = None
    track: int | None = None
    start_ms: int | None = None
    end_ms: int | None = None


class CanonicalBlock(BaseModel):
    stable_id: str
    kind: BlockKind
    text: str
    reading_order: int
    structure_path: list[str] = Field(default_factory=list)
    parent_block_id: str | None = None
    location: Location = Field(default_factory=Location)
    provider: dict = Field(default_factory=dict)


class CanonicalDocument(BaseModel):
    schema_version: str = "canonical-v1"
    source_id: str
    content_digest: str
    media_type: str
    title: str
    blocks: list[CanonicalBlock] = Field(default_factory=list)
    provenance: dict = Field(default_factory=dict)
