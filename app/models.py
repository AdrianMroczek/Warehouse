from datetime import UTC, datetime
from enum import StrEnum

from sqlmodel import Field, Relationship, SQLModel


class OrderStatus(StrEnum):
    CREATED = "created"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class MovementType(StrEnum):
    INITIAL_STOCK = "initial_stock"
    RESTOCK = "restock"
    ADJUSTMENT = "adjustment"
    ORDER = "order"
    ORDER_CANCEL = "order_cancel"


class Category(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)

    products: list["Product"] = Relationship(back_populates="category")


class Product(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    price: float
    quantity: int

    category_id: int = Field(foreign_key="category.id")

    category: Category | None = Relationship(back_populates="products")


class Order(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    status: OrderStatus = Field(default=OrderStatus.CREATED)
    total_amount: float = Field(default=0.0)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    items: list["OrderItem"] = Relationship(back_populates="order")


class OrderItem(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="order.id")
    product_id: int = Field(foreign_key="product.id")
    quantity: int
    unit_price: float
    order: Order | None = Relationship(back_populates="items")


class StockMovement(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    product_id: int = Field(foreign_key="product.id", index=True)
    order_id: int | None = Field(default=None, foreign_key="order.id", index=True)
    movement_type: MovementType
    quantity_delta: int
    quantity_after: int
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
