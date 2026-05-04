"""Unit tests for ProductService — repository is mocked, no DB needed."""
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.product.exceptions import ProductNotFoundError
from app.product.schemas import ProductCreate, ProductPatch, ProductUpdate
from app.product.service import ProductService


def _mock_product(
    id: int = 1,
    name: str = "Test Product",
    created_by: str = "alice",
    items: list | None = None,
) -> MagicMock:
    p = MagicMock()
    p.id = id
    p.product_name = name
    p.created_by = created_by
    p.created_on = datetime.now(timezone.utc)
    p.modified_by = None
    p.modified_on = None
    p.items = items or []
    return p


def _mock_user(username: str = "alice") -> MagicMock:
    u = MagicMock()
    u.username = username
    return u


@pytest.fixture
def session() -> MagicMock:
    return MagicMock()


@pytest.fixture
def service(session: MagicMock) -> ProductService:
    return ProductService(session)


# ── list_products ─────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_list_products_returns_paginated(service: ProductService) -> None:
    product = _mock_product()
    with (
        patch.object(service._repo, "count", new=AsyncMock(return_value=1)),
        patch.object(service._repo, "list", new=AsyncMock(return_value=[product])),
    ):
        result = await service.list_products(page=1, size=20, sort="-created_on")

    assert result.total == 1
    assert result.page == 1
    assert result.pages == 1
    assert len(result.items) == 1
    assert result.items[0].product_name == "Test Product"


@pytest.mark.asyncio
async def test_list_products_empty(service: ProductService) -> None:
    with (
        patch.object(service._repo, "count", new=AsyncMock(return_value=0)),
        patch.object(service._repo, "list", new=AsyncMock(return_value=[])),
    ):
        result = await service.list_products(page=1, size=20, sort="-created_on")

    assert result.total == 0
    assert result.items == []
    assert result.pages == 0


# ── get_product ───────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_get_product_found(service: ProductService) -> None:
    product = _mock_product(id=5, name="Found Product")
    with patch.object(service._repo, "get_by_id", new=AsyncMock(return_value=product)):
        result = await service.get_product(5)

    assert result.id == 5
    assert result.product_name == "Found Product"


@pytest.mark.asyncio
async def test_get_product_not_found(service: ProductService) -> None:
    with patch.object(service._repo, "get_by_id", new=AsyncMock(return_value=None)):
        with pytest.raises(ProductNotFoundError):
            await service.get_product(999)


# ── create_product ────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_create_product(service: ProductService) -> None:
    user = _mock_user("bob")
    product = _mock_product(id=10, name="New Widget", created_by="bob")
    mock_create = AsyncMock(return_value=product)
    with patch.object(service._repo, "create", new=mock_create):
        result = await service.create_product(ProductCreate(product_name="New Widget"), user)

    assert result.product_name == "New Widget"
    assert result.created_by == "bob"
    mock_create.assert_called_once_with(product_name="New Widget", created_by="bob")


# ── replace_product ───────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_replace_product_success(service: ProductService) -> None:
    user = _mock_user("bob")
    existing = _mock_product(id=1, name="Old")
    updated = _mock_product(id=1, name="New", created_by="alice")
    updated.modified_by = "bob"
    with (
        patch.object(service._repo, "get_by_id", new=AsyncMock(return_value=existing)),
        patch.object(service._repo, "update", new=AsyncMock(return_value=updated)),
    ):
        result = await service.replace_product(1, ProductUpdate(product_name="New"), user)

    assert result.product_name == "New"
    assert result.modified_by == "bob"


@pytest.mark.asyncio
async def test_replace_product_not_found(service: ProductService) -> None:
    with patch.object(service._repo, "get_by_id", new=AsyncMock(return_value=None)):
        with pytest.raises(ProductNotFoundError):
            await service.replace_product(1, ProductUpdate(product_name="X"), _mock_user())


# ── patch_product ─────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_patch_product_updates_name(service: ProductService) -> None:
    user = _mock_user("carol")
    existing = _mock_product(id=2, name="Original")
    patched = _mock_product(id=2, name="Patched")
    patched.modified_by = "carol"
    mock_update = AsyncMock(return_value=patched)
    with (
        patch.object(service._repo, "get_by_id", new=AsyncMock(return_value=existing)),
        patch.object(service._repo, "update", new=mock_update),
    ):
        result = await service.patch_product(2, ProductPatch(product_name="Patched"), user)

    assert result.product_name == "Patched"
    mock_update.assert_called_once_with(existing, "Patched", "carol")


@pytest.mark.asyncio
async def test_patch_product_keeps_name_when_null(service: ProductService) -> None:
    user = _mock_user("carol")
    existing = _mock_product(id=2, name="Keep Me")
    mock_update = AsyncMock(return_value=existing)
    with (
        patch.object(service._repo, "get_by_id", new=AsyncMock(return_value=existing)),
        patch.object(service._repo, "update", new=mock_update),
    ):
        await service.patch_product(2, ProductPatch(product_name=None), user)

    mock_update.assert_called_once_with(existing, "Keep Me", "carol")


@pytest.mark.asyncio
async def test_patch_product_not_found(service: ProductService) -> None:
    with patch.object(service._repo, "get_by_id", new=AsyncMock(return_value=None)):
        with pytest.raises(ProductNotFoundError):
            await service.patch_product(1, ProductPatch(), _mock_user())


# ── delete_product ────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_delete_product_success(service: ProductService) -> None:
    product = _mock_product()
    mock_delete = AsyncMock()
    with (
        patch.object(service._repo, "get_by_id", new=AsyncMock(return_value=product)),
        patch.object(service._repo, "delete", new=mock_delete),
    ):
        await service.delete_product(1)

    mock_delete.assert_called_once_with(product)


@pytest.mark.asyncio
async def test_delete_product_not_found(service: ProductService) -> None:
    with patch.object(service._repo, "get_by_id", new=AsyncMock(return_value=None)):
        with pytest.raises(ProductNotFoundError):
            await service.delete_product(1)
