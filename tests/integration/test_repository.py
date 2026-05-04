"""
Integration tests for repositories. These run against a real SQLite DB
(SQLite+aiosqlite is used for local runs; configure to PostgreSQL via
Testcontainers for CI by setting TEST_DATABASE_URL env var).
"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.repository import UserRepository
from app.core.security import hash_password
from app.item.repository import ItemRepository
from app.product.repository import ProductRepository


@pytest.mark.asyncio
async def test_create_and_get_user(session: AsyncSession) -> None:
    repo = UserRepository(session)
    user = await repo.create(
        email="integ@example.com",
        username="integuser",
        hashed_password=hash_password("password123"),
    )
    await session.commit()
    fetched = await repo.get_by_id(user.id)
    assert fetched is not None
    assert fetched.email == "integ@example.com"


@pytest.mark.asyncio
async def test_create_and_list_products(session: AsyncSession) -> None:
    repo = ProductRepository(session)
    p1 = await repo.create(product_name="Integration Product 1", created_by="admin")
    p2 = await repo.create(product_name="Integration Product 2", created_by="admin")
    await session.commit()

    count = await repo.count()
    assert count >= 2

    products = await repo.list(page=1, size=10, sort="-created_on")
    ids = [p.id for p in products]
    assert p1.id in ids
    assert p2.id in ids


@pytest.mark.asyncio
async def test_update_product(session: AsyncSession) -> None:
    repo = ProductRepository(session)
    product = await repo.create(product_name="Original", created_by="admin")
    await session.commit()

    updated = await repo.update(product, "Updated", "modifier")
    await session.commit()
    assert updated.product_name == "Updated"
    assert updated.modified_by == "modifier"


@pytest.mark.asyncio
async def test_delete_product(session: AsyncSession) -> None:
    repo = ProductRepository(session)
    product = await repo.create(product_name="To Delete", created_by="admin")
    await session.commit()
    pid = product.id

    await repo.delete(product)
    await session.commit()

    result = await repo.get_by_id(pid)
    assert result is None


# ── ItemRepository ────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_create_and_list_items(session: AsyncSession) -> None:
    product = await ProductRepository(session).create(product_name="Item Host", created_by="admin")
    await session.commit()

    repo = ItemRepository(session)
    i1 = await repo.create(product_id=product.id, quantity=10)
    i2 = await repo.create(product_id=product.id, quantity=20)
    await session.commit()

    items = await repo.list_by_product(product.id)
    ids = [i.id for i in items]
    assert i1.id in ids
    assert i2.id in ids


@pytest.mark.asyncio
async def test_get_item_by_id(session: AsyncSession) -> None:
    product = await ProductRepository(session).create(product_name="Get Item Host", created_by="admin")
    await session.commit()

    repo = ItemRepository(session)
    item = await repo.create(product_id=product.id, quantity=5)
    await session.commit()

    fetched = await repo.get_by_id(item.id)
    assert fetched is not None
    assert fetched.quantity == 5


@pytest.mark.asyncio
async def test_update_item(session: AsyncSession) -> None:
    product = await ProductRepository(session).create(product_name="Update Item Host", created_by="admin")
    await session.commit()

    repo = ItemRepository(session)
    item = await repo.create(product_id=product.id, quantity=1)
    await session.commit()

    updated = await repo.update(item, 99)
    await session.commit()
    assert updated.quantity == 99


@pytest.mark.asyncio
async def test_delete_item(session: AsyncSession) -> None:
    product = await ProductRepository(session).create(product_name="Del Item Host", created_by="admin")
    await session.commit()

    repo = ItemRepository(session)
    item = await repo.create(product_id=product.id, quantity=7)
    await session.commit()
    iid = item.id

    await repo.delete(item)
    await session.commit()

    assert await repo.get_by_id(iid) is None
