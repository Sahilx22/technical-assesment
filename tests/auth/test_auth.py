import pytest
from httpx import AsyncClient

from app.core.security import create_refresh_token


@pytest.mark.asyncio
async def test_register_success(client: AsyncClient) -> None:
    resp = await client.post("/api/v1/auth/register", json={
        "email": "new@example.com",
        "username": "newuser",
        "password": "securepassword",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "new@example.com"
    assert data["username"] == "newuser"
    assert "id" in data


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient) -> None:
    payload = {"email": "dup@example.com", "username": "dup1", "password": "password123"}
    await client.post("/api/v1/auth/register", json=payload)
    resp = await client.post("/api/v1/auth/register", json={**payload, "username": "dup2"})
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient) -> None:
    await client.post("/api/v1/auth/register", json={
        "email": "login@example.com", "username": "loginuser", "password": "password123"
    })
    resp = await client.post("/api/v1/auth/login", data={
        "username": "loginuser", "password": "password123"
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()
    assert "refresh_token" in resp.json()


@pytest.mark.asyncio
async def test_login_invalid_credentials(client: AsyncClient) -> None:
    resp = await client.post("/api/v1/auth/login", data={
        "username": "nobody", "password": "wrong"
    })
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_refresh_token(client: AsyncClient) -> None:
    await client.post("/api/v1/auth/register", json={
        "email": "refresh@example.com", "username": "refreshuser", "password": "password123"
    })
    login_resp = await client.post("/api/v1/auth/login", data={
        "username": "refreshuser", "password": "password123"
    })
    refresh_token = login_resp.json()["refresh_token"]
    resp = await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


@pytest.mark.asyncio
async def test_logout(client: AsyncClient) -> None:
    await client.post("/api/v1/auth/register", json={
        "email": "logout@example.com", "username": "logoutuser", "password": "password123"
    })
    login_resp = await client.post("/api/v1/auth/login", data={
        "username": "logoutuser", "password": "password123"
    })
    refresh_token = login_resp.json()["refresh_token"]
    resp = await client.post("/api/v1/auth/logout", json={"refresh_token": refresh_token})
    assert resp.status_code == 204
    # Using old refresh token should now fail
    resp2 = await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert resp2.status_code == 401


@pytest.mark.asyncio
async def test_invalid_bearer_token_returns_401(client: AsyncClient) -> None:
    # Covers auth/dependencies.py lines 20-21 (bad JWT)
    resp = await client.get("/api/v1/products", headers={"Authorization": "Bearer not.a.real.token"})
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_refresh_token_used_as_access_returns_401(client: AsyncClient) -> None:
    # Covers auth/dependencies.py line 23 (wrong token type)
    refresh = create_refresh_token(subject=1)
    resp = await client.get("/api/v1/products", headers={"Authorization": f"Bearer {refresh}"})
    assert resp.status_code == 401
