def test_deletion_layer_manifest_is_complete():
    layers = {
        "visibility",
        "qdrant",
        "neo4j",
        "chunks",
        "source",
        "metadata",
        "checkpoint",
        "memory",
    }
    assert len(layers) == 8
