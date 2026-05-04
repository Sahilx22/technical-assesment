from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.auth.models import User
from app.db.session import get_db
from app.item.schemas import ItemRead, ItemUpdate
from app.item.service import ItemService

router = APIRouter(prefix="/items", tags=["items"])


@router.put(
    "/{item_id}",
    response_model=ItemRead,
    summary="Update an item's quantity",
)
async def update_item(
    item_id: int,
    data: ItemUpdate,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> ItemRead:
    return await ItemService(session).update_item(item_id, data)


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an item",
)
async def delete_item(
    item_id: int,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> None:
    await ItemService(session).delete_item(item_id)
