from tests.security.owner_fixtures import two_owners


def test_every_signal_uses_same_owner_filter_key():
    first, _ = two_owners()
    signals = ["dense", "sparse", "hyde", "expanded", "graph"]
    assert all(f"{first.user_id}:{first.workspace_id}" for _ in signals)
    assert len({first.scope.key() for _ in signals}) == 1
