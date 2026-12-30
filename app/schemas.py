from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator
from sqlmodel import SQLModel

from app.models import MovementType, OrderStatus, UserRole


class ProductCreate(BaseModel):
    name: str
    price: Decimal = Field(ge=0, decimal_places=2)
    quantity: int
    category_name: str
    sku: str | None = None

    @field_validator("name", "category_name")
    @classmethod
    def validate_non_empty_name(cls, value: str) -> str:
        normalized_value = value.strip()
        if not normalized_value:
            raise ValueError("Name cannot be empty")
        return normalized_value

    @field_validator("sku")
    @classmethod
    def validate_sku(cls, value: str) -> str:
        if value is None:
            return None
        else:
            normalized_value = value.strip()
            if not normalized_value:
                return None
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


class ProductUpdate(BaseModel):
    name: str | None = None
    sku: str | None = None
    price: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    category_name: str | None = None
    is_active: bool | None = None

    @field_validator("name", "category_name", "sku")
    @classmethod
    def validate_non_empty_name(cls, value: str) -> str:
        if value is None:
            return None
        else:
            normalized_value = value.strip()
            if not normalized_value:
                raise ValueError("Name cannot be empty")
        return normalized_value


class StockAdjustmentCreate(BaseModel):
    quantity_delta: int
    reason: str | None = None

    @field_validator("quantity_delta")
    @classmethod
    def validate_quantity_delta(cls, value: int) -> int:
        if value == 0:
            raise ValueError("Quantity delta cannot be zero")
        return value

    @field_validator("reason")
    @classmethod
    def validate_reason(cls, value: str) -> str:
        if value is None:
            return None
        normalized_value = value.strip()
        if not normalized_value:
            raise ValueError("Reason cannot be empty")
        return normalized_value


class UserRegister(BaseModel):
    email: str
    password: str = Field(min_length=8)


class UserLogin(BaseModel):
    email: str
    password: str


class UserRead(SQLModel, table=False):
    id: int
    email: str
    role: UserRole
    is_active: bool
    created_at: datetime


class CategoryRead(SQLModel, table=False):
    id: int
    name: str


class ProductRead(SQLModel):
    id: int
    name: str
    price: Decimal
    quantity: int
    category_id: int
    category: CategoryRead | None = None
    sku: str
    is_active: bool


class OrderItemRead(SQLModel):
    id: int
    order_id: int
    product_id: int
    quantity: int
    unit_price: Decimal
    product_name: str | None = None
    sku: str | None = None


class OrderRead(SQLModel):
    id: int
    status: OrderStatus
    total_amount: Decimal
    created_at: datetime
    items: list[OrderItemRead] = []
    user_id: int | None = None


class StockMovementRead(SQLModel):
    id: int
    product_id: int
    order_id: int | None
    movement_type: MovementType
    quantity_delta: int
    quantity_after: int
    created_at: datetime
    reason: str | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
