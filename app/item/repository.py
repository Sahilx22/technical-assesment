from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.item.models import Item


class ItemRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_by_product(self, product_id: int) -> list[Item]:
        result = await self._session.execute(
            select(Item).where(Item.product_id == product_id)
        )
        return list(result.scalars().all())

    async def get_by_id(self, item_id: int) -> Item | None:
        result = await self._session.execute(select(Item).where(Item.id == item_id))
        return result.scalar_one_or_none()

    async def create(self, product_id: int, quantity: int) -> Item:
        item = Item(product_id=product_id, quantity=quantity)
        self._session.add(item)
        await self._session.flush()
        await self._session.refresh(item)
        return item

    async def update(self, item: Item, quantity: int) -> Item:
        item.quantity = quantity
        await self._session.flush()
        return item

    async def delete(self, item: Item) -> None:
        await self._session.delete(item)
        await self._session.flush()
