from tests.security.owner_fixtures import two_owners


def test_memory_scope_differs_by_user_and_workspace():
    first, second = two_owners()
    assert first.scope.key() != second.scope.key()
