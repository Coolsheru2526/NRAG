import asyncio

from nexus.providers.local import LocalReranker


def test_reranker_prefers_query_overlap():
    result = asyncio.run(
        LocalReranker().rerank("graph citation", ["other text", "graph citation evidence"], 2)
    )
    assert result[0][0] == 1
