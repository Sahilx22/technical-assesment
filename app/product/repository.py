from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.product.models import Product


_SORT_MAP = {
    "created_on": Product.created_on.asc(),
    "-created_on": Product.created_on.desc(),
    "product_name": Product.product_name.asc(),
    "-product_name": Product.product_name.desc(),
    "id": Product.id.asc(),
    "-id": Product.id.desc(),
}


class ProductRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def count(self) -> int:
        result = await self._session.execute(select(func.count()).select_from(Product))
        return result.scalar_one()

    async def list(self, *, page: int, size: int, sort: str) -> list[Product]:
        order = _SORT_MAP.get(sort, Product.created_on.desc())
        stmt = (
            select(Product)
            .options(selectinload(Product.items))
            .order_by(order)
            .offset((page - 1) * size)
            .limit(size)
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, product_id: int) -> Product | None:
        stmt = (
            select(Product)
            .options(selectinload(Product.items))
            .where(Product.id == product_id)
        )
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, product_name: str, created_by: str) -> Product:
        product = Product(product_name=product_name, created_by=created_by)
        self._session.add(product)
        await self._session.flush()
        await self._session.refresh(product, ["items"])
        return product

    async def update(
        self, product: Product, product_name: str, modified_by: str
    ) -> Product:
        product.product_name = product_name
        product.modified_by = modified_by
        product.modified_on = datetime.now(timezone.utc)
        await self._session.flush()
        return product

    async def delete(self, product: Product) -> None:
        await self._session.delete(product)
        await self._session.flush()
