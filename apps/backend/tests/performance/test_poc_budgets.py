from nexus.platform.config import get_settings


def test_poc_budgets_are_finite_and_documented():
    settings = get_settings()
    assert 8 <= settings.final_passages <= 12
    assert settings.max_retrieval_retries <= 2
    assert settings.max_answer_retries <= 1
    assert settings.graph_depth <= 2
