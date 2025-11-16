from __future__ import annotations

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_create_and_read_flow(async_client):
    payload = {
        "title": "The Pragmatic Programmer",
        "author": "Andy Hunt",
        "description": "Classic.",
    }
    create_response = await async_client.post("/items/", json=payload)
    assert create_response.status_code == 201
    created = create_response.json()
    assert created["title"] == payload["title"]
    assert created["code"].startswith("BK-")
    assert created["is_active"] is True

    list_response = await async_client.get("/items/", params={"limit": 5})
    assert list_response.status_code == 200
    listing = list_response.json()
    assert listing["total"] == 1
    assert len(listing["items"]) == 1
    assert listing["items"][0]["title"] == payload["title"]
    assert listing["items"][0]["is_active"] is True

    detail_response = await async_client.get(f"/items/{created['id']}")
    assert detail_response.status_code == 200
    detail = detail_response.json()
    assert detail["id"] == created["id"]
    assert detail["is_active"] is True


@pytest.mark.asyncio
async def test_missing_book_returns_404(async_client):
    response = await async_client.get("/items/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Book not found"


@pytest.mark.asyncio
async def test_delete_marks_book_inactive(async_client):
    payload = {"title": "Delete Me", "author": "Tester", "description": None}
    create_response = await async_client.post("/items/", json=payload)
    book_id = create_response.json()["id"]

    delete_response = await async_client.delete(f"/items/{book_id}")
    assert delete_response.status_code == 204

    detail_response = await async_client.get(f"/items/{book_id}")
    assert detail_response.status_code == 404

    list_response = await async_client.get("/items/")
    listing = list_response.json()
    assert all(item["id"] != book_id for item in listing["items"])


@pytest.mark.asyncio
async def test_list_endpoint_returns_descending_order(async_client):
    payload_one = {
        "title": "First Book",
        "author": "Tester",
        "description": None,
    }
    payload_two = {
        "title": "Second Book",
        "author": "Tester",
        "description": None,
    }

    first = await async_client.post("/items/", json=payload_one)
    second = await async_client.post("/items/", json=payload_two)
    assert first.status_code == 201
    assert second.status_code == 201

    response = await async_client.get("/items/", params={"limit": 5})
    items = response.json()["items"]
    assert len(items) >= 2
    assert items[0]["id"] == second.json()["id"]
    assert items[1]["id"] == first.json()["id"]


@pytest.mark.asyncio
async def test_request_without_api_key_is_rejected():
    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport, base_url="http://testserver"
    ) as client:
        response = await client.get("/items/")
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or missing API key"
