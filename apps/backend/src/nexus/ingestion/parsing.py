import csv
import io
import re
from pathlib import Path

from bs4 import BeautifulSoup

from nexus.chunking.identifiers import stable_id
from nexus.ingestion.parsers.unstructured_parser import parse_unstructured, supports
from nexus.ingestion.schemas import CanonicalBlock, CanonicalDocument, Location
from nexus.platform.config import get_settings


def parse_source(
    filename: str,
    content: bytes,
    media_type: str,
    source_id: str,
    digest: str,
) -> CanonicalDocument:
    parser_provider = get_settings().parser_provider.lower()
    if parser_provider in {"auto", "unstructured"} and supports(filename):
        try:
            parsed = parse_unstructured(filename, content, media_type, source_id, digest)
            if parsed.blocks:
                return parsed
        except Exception:
            if parser_provider == "unstructured":
                raise
    suffix = Path(filename).suffix.lower()
    provider = "docling-local-adapter"
    raw_blocks: list[tuple[str, str, Location]] = []

    if suffix in {".txt", ".md"}:
        text = content.decode("utf-8", errors="replace")
        raw_blocks = _paragraphs(text)
    elif suffix in {".html", ".htm"}:
        soup = BeautifulSoup(content.decode("utf-8", errors="replace"), "html.parser")
        for node in soup.find_all(["h1", "h2", "h3", "p", "li", "table"]):
            kind = (
                "heading"
                if node.name.startswith("h")
                else "table"
                if node.name == "table"
                else "paragraph"
            )
            raw_blocks.append((kind, node.get_text(" ", strip=True), Location(page=1)))
    elif suffix == ".csv":
        csv_rows = list(csv.reader(io.StringIO(content.decode("utf-8", errors="replace"))))
        raw_blocks = [("table", " | ".join(row), Location(sheet="CSV")) for row in csv_rows if row]
    elif suffix == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(content))
        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            raw_blocks.extend(
                (kind, value, Location(page=page_number)) for kind, value, _ in _paragraphs(text)
            )
    elif suffix == ".docx":
        from docx import Document

        document = Document(io.BytesIO(content))
        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                style = paragraph.style
                kind = "heading" if style and style.name.startswith("Heading") else "paragraph"
                raw_blocks.append((kind, paragraph.text.strip(), Location()))
        for table_index, table in enumerate(document.tables, start=1):
            text = "\n".join(" | ".join(cell.text for cell in row.cells) for row in table.rows)
            raw_blocks.append(("table", text, Location(image_region=f"table-{table_index}")))
    elif suffix == ".pptx":
        from pptx import Presentation

        presentation = Presentation(io.BytesIO(content))
        for slide_number, slide in enumerate(presentation.slides, start=1):
            for shape in slide.shapes:
                text = getattr(shape, "text", "").strip()
                if text:
                    raw_blocks.append(("paragraph", text, Location(slide=slide_number)))
                if getattr(shape, "has_table", False):
                    table_text = "\n".join(
                        " | ".join(cell.text for cell in row.cells) for row in shape.table.rows
                    )
                    raw_blocks.append(("table", table_text, Location(slide=slide_number)))
    elif suffix == ".xlsx":
        from openpyxl import load_workbook

        workbook = load_workbook(io.BytesIO(content), data_only=True, read_only=True)
        for sheet in workbook.worksheets:
            sheet_rows: list[str] = []
            for row in sheet.iter_rows(values_only=True):
                values = ["" if value is None else str(value) for value in row]
                if any(values):
                    sheet_rows.append(" | ".join(values))
            if sheet_rows:
                raw_blocks.append(
                    ("table", "\n".join(sheet_rows[:500]), Location(sheet=sheet.title))
                )
    elif suffix in {".png", ".jpg", ".jpeg"}:
        raw_blocks = [
            (
                "visual_description",
                "Image uploaded; OCR or visual provider can enrich this block.",
                Location(image_region="full-image"),
            )
        ]
        provider = "image-adapter"
    elif suffix in {".wav", ".mp3", ".m4a", ".mp4"}:
        raw_blocks = [
            (
                "transcript",
                "Audio/video uploaded; transcription provider can enrich this block.",
                Location(track=1, start_ms=0),
            )
        ]
        provider = "media-adapter"
    else:
        raise ValueError("unsupported file")

    blocks: list[CanonicalBlock] = []
    for order, (kind, text, location) in enumerate(raw_blocks):
        clean = " ".join(text.split()).strip()
        if not clean:
            continue
        blocks.append(
            CanonicalBlock(
                stable_id=stable_id("block", source_id, order, clean[:80]),
                kind=kind,  # type: ignore[arg-type]
                text=clean[:100_000],
                reading_order=len(blocks),
                location=location,
                provider={"name": provider, "version": "poc-v1"},
            )
        )
    return CanonicalDocument(
        source_id=source_id,
        content_digest=digest,
        media_type=media_type,
        title=Path(filename).stem,
        blocks=blocks,
        provenance={"parser": provider, "filename": filename},
    )


def _paragraphs(text: str) -> list[tuple[str, str, Location]]:
    result = []
    for part in re.split(r"\n\s*\n|\r?\n", text):
        clean = part.strip()
        if clean:
            result.append(
                (
                    "heading" if len(clean) < 100 and clean.isupper() else "paragraph",
                    clean,
                    Location(),
                )
            )
    return result
