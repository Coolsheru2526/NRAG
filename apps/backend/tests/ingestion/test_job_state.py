from nexus.platform.config import get_settings


def test_ingestion_retry_policy_is_bounded():
    assert get_settings().worker_retries == 3
    assert 0 <= get_settings().max_retrieval_retries <= 2
