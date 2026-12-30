from tests.security.owner_fixtures import two_owners


def test_agent_identity_is_owner_scoped():
    first, second = two_owners()
    assert first.scope.key() != second.scope.key()
