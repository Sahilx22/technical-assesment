from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    product_name: str = Field(..., min_length=1, max_length=255)


class ProductUpdate(BaseModel):
    product_name: str = Field(..., min_length=1, max_length=255)


class ProductPatch(BaseModel):
    product_name: str | None = Field(None, min_length=1, max_length=255)


class ItemRead(BaseModel):
    id: int
    product_id: int
    quantity: int

    model_config = {"from_attributes": True}


class ProductRead(BaseModel):
    id: int
    product_name: str
    created_by: str
    created_on: datetime
    modified_by: str | None
    modified_on: datetime | None
    items: list[ItemRead] = []

    model_config = {"from_attributes": True}


class PaginatedProducts(BaseModel):
    items: list[ProductRead]
    total: int
    page: int
    size: int
    pages: int


SortField = Literal["created_on", "-created_on", "product_name", "-product_name", "id", "-id"]
