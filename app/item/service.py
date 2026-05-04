from sqlalchemy.ext.asyncio import AsyncSession

from app.item.exceptions import ItemNotFoundError
from app.item.repository import ItemRepository
from app.item.schemas import ItemCreate, ItemRead, ItemUpdate
from app.product.exceptions import ProductNotFoundError
from app.product.repository import ProductRepository


class ItemService:
    def __init__(self, session: AsyncSession) -> None:
        self._repo = ItemRepository(session)
        self._product_repo = ProductRepository(session)

    async def list_items(self, product_id: int) -> list[ItemRead]:
        product = await self._product_repo.get_by_id(product_id)
        if not product:
            raise ProductNotFoundError()
        items = await self._repo.list_by_product(product_id)
        return [ItemRead.model_validate(i) for i in items]

    async def create_item(self, product_id: int, data: ItemCreate) -> ItemRead:
        product = await self._product_repo.get_by_id(product_id)
        if not product:
            raise ProductNotFoundError()
        item = await self._repo.create(product_id, data.quantity)
        return ItemRead.model_validate(item)

    async def update_item(self, item_id: int, data: ItemUpdate) -> ItemRead:
        item = await self._repo.get_by_id(item_id)
        if not item:
            raise ItemNotFoundError()
        updated = await self._repo.update(item, data.quantity)
        return ItemRead.model_validate(updated)

    async def delete_item(self, item_id: int) -> None:
        item = await self._repo.get_by_id(item_id)
        if not item:
            raise ItemNotFoundError()
        await self._repo.delete(item)
