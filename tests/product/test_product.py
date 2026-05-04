import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_product(client: AsyncClient, auth_headers: dict) -> None:
    resp = await client.post(
        "/api/v1/products",
        json={"product_name": "Widget Pro"},
        headers=auth_headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["product_name"] == "Widget Pro"
    assert "created_by" in data
    assert "id" in data


@pytest.mark.asyncio
async def test_list_products(client: AsyncClient, auth_headers: dict) -> None:
    await client.post("/api/v1/products", json={"product_name": "List Product"}, headers=auth_headers)
    resp = await client.get("/api/v1/products", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data


@pytest.mark.asyncio
async def test_get_product(client: AsyncClient, auth_headers: dict) -> None:
    create = await client.post(
        "/api/v1/products", json={"product_name": "GetMe"}, headers=auth_headers
    )
    pid = create.json()["id"]
    resp = await client.get(f"/api/v1/products/{pid}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["id"] == pid


@pytest.mark.asyncio
async def test_get_product_not_found(client: AsyncClient, auth_headers: dict) -> None:
    resp = await client.get("/api/v1/products/999999", headers=auth_headers)
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_replace_product(client: AsyncClient, auth_headers: dict) -> None:
    create = await client.post(
        "/api/v1/products", json={"product_name": "Old Name"}, headers=auth_headers
    )
    pid = create.json()["id"]
    resp = await client.put(
        f"/api/v1/products/{pid}",
        json={"product_name": "New Name"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["product_name"] == "New Name"
    assert resp.json()["modified_by"] is not None


@pytest.mark.asyncio
async def test_patch_product(client: AsyncClient, auth_headers: dict) -> None:
    create = await client.post(
        "/api/v1/products", json={"product_name": "Patch Me"}, headers=auth_headers
    )
    pid = create.json()["id"]
    resp = await client.patch(
        f"/api/v1/products/{pid}",
        json={"product_name": "Patched"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["product_name"] == "Patched"


@pytest.mark.asyncio
async def test_delete_product(client: AsyncClient, auth_headers: dict) -> None:
    create = await client.post(
        "/api/v1/products", json={"product_name": "Delete Me"}, headers=auth_headers
    )
    pid = create.json()["id"]
    resp = await client.delete(f"/api/v1/products/{pid}", headers=auth_headers)
    assert resp.status_code == 204
    resp2 = await client.get(f"/api/v1/products/{pid}", headers=auth_headers)
    assert resp2.status_code == 404


@pytest.mark.asyncio
async def test_product_items(client: AsyncClient, auth_headers: dict) -> None:
    create = await client.post(
        "/api/v1/products", json={"product_name": "Item Host"}, headers=auth_headers
    )
    pid = create.json()["id"]
    item_resp = await client.post(
        f"/api/v1/products/{pid}/items",
        json={"quantity": 10},
        headers=auth_headers,
    )
    assert item_resp.status_code == 201
    assert item_resp.json()["quantity"] == 10
    list_resp = await client.get(f"/api/v1/products/{pid}/items", headers=auth_headers)
    assert list_resp.status_code == 200
    assert len(list_resp.json()) >= 1


@pytest.mark.asyncio
async def test_unauthorized_access(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/products")
    assert resp.status_code == 401
