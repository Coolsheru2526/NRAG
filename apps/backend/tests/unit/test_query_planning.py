from nexus.retrieval.models import RetrievalPlan


def test_hyde_and_graph_are_independent_signals():
    simple = RetrievalPlan(hyde_enabled=False, graph_enabled=False)
    complex = RetrievalPlan(hyde_enabled=True, graph_enabled=True)
    assert not simple.hyde_enabled and not simple.graph_enabled
    assert complex.hyde_enabled and complex.graph_enabled
