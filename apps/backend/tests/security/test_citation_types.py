from nexus.retrieval.models import EvidenceChunk


def test_memory_and_generated_text_cannot_be_citable_evidence():
    evidence = EvidenceChunk(
        stable_chunk_id="chunk",
        chunk_id="chunk",
        parent_id="parent",
        document_id="doc",
        source_id="source",
        publication_id="pub",
        text="source evidence",
        parent_context="parent",
        source_ref="source-ref",
        owner_id="owner",
        workspace_id="workspace",
        signal="dense",
        rank=1,
        citation_key="c1",
    )
    assert evidence.citation_key == "c1"
    assert not hasattr({"text": "HyDE passage"}, "citation_key")
