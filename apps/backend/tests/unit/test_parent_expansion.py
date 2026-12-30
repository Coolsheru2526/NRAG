from nexus.retrieval.models import EvidenceChunk


def test_parent_context_is_bounded_source_data():
    item = EvidenceChunk(
        stable_chunk_id="c",
        chunk_id="c",
        parent_id="p",
        document_id="d",
        source_id="s",
        publication_id="pub",
        text="child",
        parent_context="parent",
        source_ref="s#1",
        owner_id="o",
        workspace_id="w",
        signal="dense",
        rank=1,
        citation_key="c1",
    )
    assert item.parent_context == "parent"
    assert item.citation_key
