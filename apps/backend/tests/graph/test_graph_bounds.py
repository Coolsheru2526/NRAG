import pytest

from nexus.graph.templates import get_template


def test_only_allowlisted_templates_are_available():
    assert "$owner_id" in get_template("traverse")
    with pytest.raises(ValueError):
        get_template("MATCH (n) DELETE n")
