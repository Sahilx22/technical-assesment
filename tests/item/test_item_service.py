"""Unit tests for ItemService — repositories are mocked, no DB needed."""
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.item.exceptions import ItemNotFoundError
from app.item.schemas import ItemCreate, ItemUpdate
from app.item.service import ItemService
from app.product.exceptions import ProductNotFoundError


def _mock_item(id: int = 1, product_id: int = 1, quantity: int = 10) -> MagicMock:
    i = MagicMock()
    i.id = id
    i.product_id = product_id
    i.quantity = quantity
    return i


def _mock_product(id: int = 1) -> MagicMock:
    p = MagicMock()
    p.id = id
    p.items = []
    return p


@pytest.fixture
def svc() -> ItemService:
    svc = ItemService(MagicMock())
    svc._repo = MagicMock()
    svc._product_repo = MagicMock()
    return svc


# ── list_items ─────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_list_items_returns_list(svc: ItemService) -> None:
    svc._product_repo.get_by_id = AsyncMock(return_value=_mock_product())
    svc._repo.list_by_product = AsyncMock(return_value=[_mock_item(quantity=5), _mock_item(id=2, quantity=15)])

    result = await svc.list_items(1)

    assert len(result) == 2
    assert result[0].quantity == 5
    assert result[1].quantity == 15


@pytest.mark.asyncio
async def test_list_items_product_not_found(svc: ItemService) -> None:
    svc._product_repo.get_by_id = AsyncMock(return_value=None)

    with pytest.raises(ProductNotFoundError):
        await svc.list_items(999)


@pytest.mark.asyncio
async def test_list_items_empty(svc: ItemService) -> None:
    svc._product_repo.get_by_id = AsyncMock(return_value=_mock_product())
    svc._repo.list_by_product = AsyncMock(return_value=[])

    result = await svc.list_items(1)

    assert result == []


# ── create_item ────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_create_item_success(svc: ItemService) -> None:
    svc._product_repo.get_by_id = AsyncMock(return_value=_mock_product())
    svc._repo.create = AsyncMock(return_value=_mock_item(quantity=42))

    result = await svc.create_item(1, ItemCreate(quantity=42))

    assert result.quantity == 42
    svc._repo.create.assert_called_once_with(1, 42)


@pytest.mark.asyncio
async def test_create_item_product_not_found(svc: ItemService) -> None:
    svc._product_repo.get_by_id = AsyncMock(return_value=None)

    with pytest.raises(ProductNotFoundError):
        await svc.create_item(999, ItemCreate(quantity=1))


# ── update_item ────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_update_item_success(svc: ItemService) -> None:
    item = _mock_item(quantity=10)
    updated = _mock_item(quantity=99)
    svc._repo.get_by_id = AsyncMock(return_value=item)
    svc._repo.update = AsyncMock(return_value=updated)

    result = await svc.update_item(1, ItemUpdate(quantity=99))

    assert result.quantity == 99
    svc._repo.update.assert_called_once_with(item, 99)


@pytest.mark.asyncio
async def test_update_item_not_found(svc: ItemService) -> None:
    svc._repo.get_by_id = AsyncMock(return_value=None)

    with pytest.raises(ItemNotFoundError):
        await svc.update_item(999, ItemUpdate(quantity=1))


# ── delete_item ────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_delete_item_success(svc: ItemService) -> None:
    item = _mock_item()
    svc._repo.get_by_id = AsyncMock(return_value=item)
    svc._repo.delete = AsyncMock()

    await svc.delete_item(1)

    svc._repo.delete.assert_called_once_with(item)


@pytest.mark.asyncio
async def test_delete_item_not_found(svc: ItemService) -> None:
    svc._repo.get_by_id = AsyncMock(return_value=None)

    with pytest.raises(ItemNotFoundError):
        await svc.delete_item(999)
