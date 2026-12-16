from sqlmodel import Field, Relationship, SQLModel, create_engine

from app.config import settings

engine = create_engine(settings.warehouse_database_url, echo=True)


class Category(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)

    products: list["Product"] = Relationship(back_populates="category")


class Product(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    price: float
    quantity: int

    category_id: int = Field(foreign_key="category.id")

    category: Category | None = Relationship(back_populates="products")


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


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


if __name__ == "__main__":
    create_db_and_tables()
