import math

from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import User
from app.product.exceptions import ProductNotFoundError
from app.product.repository import ProductRepository
from app.product.schemas import (
    PaginatedProducts,
    ProductCreate,
    ProductPatch,
    ProductRead,
    ProductUpdate,
)


class ProductService:
    def __init__(self, session: AsyncSession) -> None:
        self._repo = ProductRepository(session)

    async def list_products(
        self, *, page: int, size: int, sort: str
    ) -> PaginatedProducts:
        total = await self._repo.count()
        products = await self._repo.list(page=page, size=size, sort=sort)
        return PaginatedProducts(
            items=[ProductRead.model_validate(p) for p in products],
            total=total,
            page=page,
            size=size,
            pages=math.ceil(total / size) if size else 0,
        )

    async def get_product(self, product_id: int) -> ProductRead:
        product = await self._repo.get_by_id(product_id)
        if not product:
            raise ProductNotFoundError()
        return ProductRead.model_validate(product)

    async def create_product(self, data: ProductCreate, user: User) -> ProductRead:
        product = await self._repo.create(
            product_name=data.product_name,
            created_by=user.username,
        )
        return ProductRead.model_validate(product)

    async def replace_product(
        self, product_id: int, data: ProductUpdate, user: User
    ) -> ProductRead:
        product = await self._repo.get_by_id(product_id)
        if not product:
            raise ProductNotFoundError()
        updated = await self._repo.update(product, data.product_name, user.username)
        return ProductRead.model_validate(updated)

    async def patch_product(
        self, product_id: int, data: ProductPatch, user: User
    ) -> ProductRead:
        product = await self._repo.get_by_id(product_id)
        if not product:
            raise ProductNotFoundError()
        name = data.product_name if data.product_name is not None else product.product_name
        updated = await self._repo.update(product, name, user.username)
        return ProductRead.model_validate(updated)

    async def delete_product(self, product_id: int) -> None:
        product = await self._repo.get_by_id(product_id)
        if not product:
            raise ProductNotFoundError()
        await self._repo.delete(product)
