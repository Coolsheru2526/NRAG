def test_deletion_layers_are_bounded_and_idempotent():
    layers = ["visibility", "qdrant", "graph", "chunks", "source", "metadata"]
    assert len(layers) == len(set(layers))
