from pathlib import Path

import pytest

from nexus.ingestion.parsers import unstructured_parser
from nexus.ingestion.schemas import CanonicalDocument


def test_unstructured_markdown_adapter_is_canonical(monkeypatch):
    class Metadata:
        @staticmethod
        def to_dict():
            return {"page_number": 1}

    class Element:
        category = "Title"
        text = "NRAG1"
        metadata = Metadata()

    def fake_partition(*, filename):
        assert Path(filename).suffix == ".md"
        return [Element()]

    pytest.importorskip("unstructured")
    monkeypatch.setattr("unstructured.partition.auto.partition", fake_partition)
    result = unstructured_parser.parse_unstructured(
        "sample.md", b"# NRAG1", "text/markdown", "source", "digest"
    )
    assert isinstance(result, CanonicalDocument)
    assert result.blocks[0].kind == "heading"
    assert result.blocks[0].location.page == 1
