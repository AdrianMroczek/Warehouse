from sqlmodel import SQLModel, Field, create_engine, Relationship
from typing import List, Optional
from app.config import settings

engine = create_engine(settings.warehouse_database_url, echo=True)

class Category(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)

    products: List["Product"] = Relationship(back_populates="category")

class Product(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    price: float
    quantity: int

    category_id: int = Field(foreign_key="category.id")

    category: Optional[Category] = Relationship(back_populates="products")

class CategoryRead(SQLModel, table=False):
    id: int
    name: str

class ProductRead(SQLModel):
    id: int
    name: str
    price: float
    quantity: int
    category_id: int
    category: Optional[CategoryRead] = None

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

if __name__ == "__main__":
    create_db_and_tables()