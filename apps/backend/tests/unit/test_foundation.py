from uuid import uuid4

import pytest
from fastapi import HTTPException

from nexus.auth.passwords import hash_password, verify_password
from nexus.auth.scope import OwnerScope
from nexus.ingestion.validation import validate_upload
from nexus.platform.observability import redact


def test_password_hash_and_scope():
    encoded = hash_password("correct horse battery staple")
    assert encoded != "correct horse battery staple"
    assert verify_password(encoded, "correct horse battery staple")
    assert not verify_password(encoded, "wrong")
    scope = OwnerScope(uuid4(), uuid4())
    with pytest.raises(PermissionError):
        scope.require(uuid4(), scope.workspace_id)


def test_upload_validation_and_redaction(tmp_path):
    assert validate_upload("source.txt", "text/plain", b"safe content")
    with pytest.raises(HTTPException):
        validate_upload("source.exe", "application/octet-stream", b"MZ\x90\x00")
    value = redact({"password": "redacted", "nested": [{"api_key": "redacted"}]})
    assert value["password"] == "***"
    assert value["nested"][0]["api_key"] == "***"
