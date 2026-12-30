from pathlib import Path
from tempfile import NamedTemporaryFile

from nexus.chunking.identifiers import stable_id
from nexus.ingestion.schemas import CanonicalBlock, CanonicalDocument, Location

SUPPORTED_SUFFIXES = {
    ".pdf",
    ".docx",
    ".pptx",
    ".xlsx",
    ".html",
    ".htm",
    ".txt",
    ".md",
}

CATEGORY_KINDS = {
    "Title": "heading",
    "Header": "heading",
    "NarrativeText": "paragraph",
    "UncategorizedText": "paragraph",
    "Text": "paragraph",
    "ListItem": "list_item",
    "Table": "table",
    "CodeSnippet": "code_like",
    "Image": "image",
    "FigureCaption": "caption",
    "Footer": "footnote",
}


def supports(filename: str) -> bool:
    return Path(filename).suffix.lower() in SUPPORTED_SUFFIXES


def parse_unstructured(
    filename: str, content: bytes, media_type: str, source_id: str, digest: str
) -> CanonicalDocument:
    try:
        from unstructured.partition.auto import partition
    except ImportError as exc:
        raise RuntimeError("unstructured parser is not installed") from exc

    suffix = Path(filename).suffix.lower() or ".txt"
    with NamedTemporaryFile(suffix=suffix) as temporary:
        temporary.write(content)
        temporary.flush()
        elements = partition(filename=temporary.name)

    blocks: list[CanonicalBlock] = []
    for order, element in enumerate(elements):
        text = str(getattr(element, "text", "")).strip()
        if not text:
            continue
        category = getattr(element, "category", "UncategorizedText")
        metadata = getattr(element, "metadata", None)
        metadata_dict = {}
        if metadata is not None and hasattr(metadata, "to_dict"):
            metadata_dict = metadata.to_dict()
        page = metadata_dict.get("page_number")
        location = Location(
            page=int(page) if page is not None else None,
            sheet=metadata_dict.get("sheet_name"),
            bbox=_bbox(metadata_dict.get("coordinates")),
        )
        blocks.append(
            CanonicalBlock(
                stable_id=stable_id("block", source_id, order, str(category), text[:80]),
                kind=CATEGORY_KINDS.get(category, "paragraph"),
                text=text[:100_000],
                reading_order=len(blocks),
                location=location,
                provider={
                    "name": "unstructured",
                    "version": _unstructured_version(),
                    "category": category,
                },
            )
        )
    return CanonicalDocument(
        source_id=source_id,
        content_digest=digest,
        media_type=media_type,
        title=Path(filename).stem,
        blocks=blocks,
        provenance={
            "parser": "unstructured",
            "filename": filename,
            "element_count": len(blocks),
        },
    )


def _bbox(coordinates: object) -> list[float] | None:
    if not coordinates:
        return None
    points = getattr(coordinates, "points", None)
    if not points:
        return None
    xs = [float(point[0]) for point in points]
    ys = [float(point[1]) for point in points]
    return [min(xs), min(ys), max(xs), max(ys)]


def _unstructured_version() -> str:
    try:
        from importlib.metadata import version

        return version("unstructured")
    except Exception:
        return "configured"
