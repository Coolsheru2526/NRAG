from uuid import UUID

import pytest

from nexus.auth.service import ensure_owner


@pytest.mark.asyncio
async def test_login_and_session_contract(client, session):
    owner, _ = await ensure_owner(session, "owner@example.com", "a-very-long-owner-password")
    await session.commit()

    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "owner@example.com", "password": "a-very-long-owner-password"},
    )
    assert response.status_code == 200
    assert "nrag1_session" in response.cookies
    assert "nrag1_csrf" in response.cookies
    assert response.json()["data"]["user"]["id"] == str(owner.id)


@pytest.mark.asyncio
async def test_upload_requires_auth(client):
    response = await client.post(
        "/api/v1/documents/upload",
        files={"file": ("safe.txt", b"safe content", "text/plain")},
        headers={"Idempotency-Key": "upload-1"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_upload_and_owner_list(client, session):
    user, workspace = await ensure_owner(
        session, "upload@example.com", "a-very-long-upload-password"
    )
    await session.commit()
    token = "test-token"
    store = client.memory_session_store
    await store.create(token, user.id, workspace.id, 300)
    headers = {"X-CSRF-Token": "csrf"}
    cookies = {"nrag1_session": token, "nrag1_csrf": "csrf"}
    response = await client.post(
        "/api/v1/documents/upload",
        files={"file": ("safe.txt", b"NRAG1 source content", "text/plain")},
        headers={**headers, "Idempotency-Key": "upload-2"},
        cookies=cookies,
    )
    assert response.status_code == 200
    run_id = response.json()["data"]["ingestion_run_id"]
    assert UUID(run_id)
    listing = await client.get("/api/v1/documents", cookies=cookies)
    assert listing.status_code == 200
    assert len(listing.json()["data"]) == 1
