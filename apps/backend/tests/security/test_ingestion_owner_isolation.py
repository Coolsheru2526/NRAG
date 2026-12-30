import pytest

from tests.security.owner_fixtures import two_owners


def test_scope_mismatch_rejected():
    first, second = two_owners()
    with pytest.raises(PermissionError):
        first.scope.require(second.user_id, first.workspace_id)
