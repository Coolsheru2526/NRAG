from nexus.ingestion.parsing import parse_source


def test_text_parser_preserves_canonical_blocks():
    result = parse_source(
        "sample.txt",
        b"NRAG1 Heading\n\nGrounded source citation.",
        "text/plain",
        "source-1",
        "digest",
    )
    assert result.blocks
    assert result.blocks[0].stable_id.startswith("block_")
    assert result.blocks[0].provider["name"] == "docling-local-adapter"
