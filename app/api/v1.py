from fastapi import APIRouter

from app.auth.router import router as auth_router
from app.item.router import router as item_router
from app.product.router import router as product_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth_router)
api_router.include_router(product_router)
api_router.include_router(item_router)
