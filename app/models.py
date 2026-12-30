from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum

from sqlmodel import Field, Relationship, SQLModel

from app.helper_tools.money import from_grosze_to_zloty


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


class UserRole(StrEnum):
    ADMIN = "admin"
    EMPLOYEE = "employee"
    CUSTOMER = "customer"


class Category(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)

    products: list["Product"] = Relationship(back_populates="category")


class Product(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    price_grosze: int
    quantity: int
    sku: str = Field(index=True, unique=True)
    is_active: bool = Field(default=True)

    category_id: int = Field(foreign_key="category.id")

    category: Category | None = Relationship(back_populates="products")

    @property
    def price(self) -> Decimal:
        return from_grosze_to_zloty(self.price_grosze)


class Order(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    status: OrderStatus = Field(default=OrderStatus.CREATED)
    total_amount_grosze: int = Field(default=0)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    items: list["OrderItem"] = Relationship(back_populates="order")
    user_id: int | None = Field(default=None, foreign_key="user.id", index=True)

    @property
    def total_amount(self) -> Decimal:
        return from_grosze_to_zloty(self.total_amount_grosze)


class OrderItem(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="order.id")
    product_id: int = Field(foreign_key="product.id")
    quantity: int
    unit_price_grosze: int
    order: Order | None = Relationship(back_populates="items")
    product: Product | None = Relationship()

    @property
    def unit_price(self) -> Decimal:
        return from_grosze_to_zloty(self.unit_price_grosze)

    @property
    def product_name(self) -> str | None:
        return self.product.name if self.product else None

    @property
    def sku(self) -> str | None:
        return self.product.sku if self.product else None


class StockMovement(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    product_id: int = Field(foreign_key="product.id", index=True)
    order_id: int | None = Field(default=None, foreign_key="order.id", index=True)
    movement_type: MovementType
    quantity_delta: int
    quantity_after: int
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    reason: str | None = Field(default=None)


class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    password_hash: str
    role: UserRole = Field(default=UserRole.CUSTOMER)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
