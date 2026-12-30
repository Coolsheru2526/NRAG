from nexus.agent.graph import _after_citations, _after_grade, _after_grounding


def test_retry_routes_are_bounded():
    assert _after_grade({"document_sufficient": False, "retry_count": 0}) == "rewrite"
    assert _after_grade({"document_sufficient": False, "retry_count": 2}) == "insufficient"
    assert _after_grounding({"groundedness_score": 0, "answer_retry_count": 0}) == "regenerate"
    assert _after_grounding({"groundedness_score": 0, "answer_retry_count": 1}) == "insufficient"
    assert _after_citations({"citation_valid": False, "answer_retry_count": 1}) == "insufficient"
