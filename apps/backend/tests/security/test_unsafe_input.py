import pytest
from fastapi import HTTPException

from nexus.graph.templates import get_template
from nexus.ingestion.validation import validate_upload


def test_unsafe_query_and_file_inputs_rejected():
    with pytest.raises(ValueError):
        get_template("MATCH (n) DELETE n")
    with pytest.raises(HTTPException):
        validate_upload("bad.exe", "application/octet-stream", b"MZdanger")
