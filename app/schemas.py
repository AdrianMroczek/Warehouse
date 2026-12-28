from datetime import datetime

from pydantic import BaseModel, Field, field_validator
from sqlmodel import SQLModel

from app.models import MovementType, OrderStatus


class CategoryRead(SQLModel, table=False):
    id: int
    name: str


class ProductRead(SQLModel):
    id: int
    name: str
    price: float
    quantity: int
    category_id: int
    category: CategoryRead | None = None


class OrderItemRead(SQLModel):
    id: int
    order_id: int
    product_id: int
    quantity: int
    unit_price: float


class OrderRead(SQLModel):
    id: int
    status: OrderStatus
    total_amount: float
    created_at: datetime
    items: list[OrderItemRead] = []


class StockMovementRead(SQLModel):
    id: int
    product_id: int
    order_id: int | None
    movement_type: MovementType
    quantity_delta: int
    quantity_after: int
    created_at: datetime


class ProductCreate(BaseModel):
    name: str
    price: float = Field(ge=0)
    quantity: int
    category_name: str

    @field_validator("name", "category_name")
    @classmethod
    def validate_non_empty_name(cls, value: str) -> str:
        normalized_value = value.strip()
        if not normalized_value:
            raise ValueError("Name and category name must be non-empty")
        return normalized_value


class CategoryCreate(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def validate_non_empty_name(cls, value: str) -> str:
        normalized_value = value.strip()
        if not normalized_value:
            raise ValueError("Name cannot be empty")
        return normalized_value
