from pydantic import BaseModel, Field


class ItemCreate(BaseModel):
    quantity: int = Field(..., ge=0)


class ItemUpdate(BaseModel):
    quantity: int = Field(..., ge=0)


class ItemRead(BaseModel):
    id: int
    product_id: int
    quantity: int

    model_config = {"from_attributes": True}
