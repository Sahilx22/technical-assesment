from fastapi import APIRouter, Depends, status
from fastapi_cache.decorator import cache
from fastapi_cache import FastAPICache
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.auth.models import User
from app.core.config import settings
from app.db.session import get_db
from app.item.schemas import ItemCreate, ItemRead
from app.item.service import ItemService
from app.product.dependencies import pagination_params
from app.product.schemas import (
    PaginatedProducts,
    ProductCreate,
    ProductPatch,
    ProductRead,
    ProductUpdate,
)
from app.product.service import ProductService

router = APIRouter(prefix="/products", tags=["products"])


async def _invalidate_product_cache() -> None:
    try:
        await FastAPICache.get_backend().clear(namespace="products")
    except Exception:
        pass


@router.get(
    "",
    response_model=PaginatedProducts,
    summary="List products (paginated)",
)
@cache(expire=settings.CACHE_EXPIRE_SECONDS, namespace="products")
async def list_products(
    params: dict = Depends(pagination_params),
    session: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedProducts:
    return await ProductService(session).list_products(**params)


@router.get(
    "/{product_id}",
    response_model=ProductRead,
    summary="Get a product by ID",
)
@cache(expire=settings.CACHE_EXPIRE_SECONDS, namespace="products")
async def get_product(
    product_id: int,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> ProductRead:
    return await ProductService(session).get_product(product_id)


@router.post(
    "",
    response_model=ProductRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a product",
)
async def create_product(
    data: ProductCreate,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ProductRead:
    result = await ProductService(session).create_product(data, current_user)
    await _invalidate_product_cache()
    return result


@router.put(
    "/{product_id}",
    response_model=ProductRead,
    summary="Replace a product",
)
async def replace_product(
    product_id: int,
    data: ProductUpdate,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ProductRead:
    result = await ProductService(session).replace_product(product_id, data, current_user)
    await _invalidate_product_cache()
    return result


@router.patch(
    "/{product_id}",
    response_model=ProductRead,
    summary="Partially update a product",
)
async def patch_product(
    product_id: int,
    data: ProductPatch,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ProductRead:
    result = await ProductService(session).patch_product(product_id, data, current_user)
    await _invalidate_product_cache()
    return result


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a product",
)
async def delete_product(
    product_id: int,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> None:
    await ProductService(session).delete_product(product_id)
    await _invalidate_product_cache()


@router.get(
    "/{product_id}/items",
    response_model=list[ItemRead],
    summary="List items for a product",
)
@cache(expire=settings.CACHE_EXPIRE_SECONDS, namespace="products")
async def list_items(
    product_id: int,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[ItemRead]:
    return await ItemService(session).list_items(product_id)


@router.post(
    "/{product_id}/items",
    response_model=ItemRead,
    status_code=status.HTTP_201_CREATED,
    summary="Add an item to a product",
)
async def create_item(
    product_id: int,
    data: ItemCreate,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> ItemRead:
    result = await ItemService(session).create_item(product_id, data)
    await _invalidate_product_cache()
    return result
