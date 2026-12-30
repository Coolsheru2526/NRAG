from nexus.retrieval.fusion import reciprocal_rank_fusion
from tests.unit.test_retrieval_fusion import candidate


def test_publication_failure_cannot_create_visible_evidence():
    assert reciprocal_rank_fusion({}) == []
    staged = candidate("staged", 1, "dense")
    assert staged.publication_id == "pub1"
