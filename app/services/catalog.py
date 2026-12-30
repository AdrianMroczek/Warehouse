from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.helper_tools.money import from_zloty_to_grosze
from app.models import Category, MovementType, OrderItem, Product, StockMovement
from app.schemas import CategoryCreate, ProductCreate


def add_product(session: Session, product_in: ProductCreate):
    """Add new product to the catalog."""
    statement_prod = select(Product).where(Product.name == product_in.name)
    existing_product = session.exec(statement_prod).first()
    if not existing_product and product_in.quantity < 0:
        raise HTTPException(
            status_code=400,
            detail="Stock quantity cannot be negative",
        )
    statement = select(Category).where(Category.name == product_in.category_name)
    category = session.exec(statement).first()

    if not category:
        category = Category(name=product_in.category_name)
        session.add(category)
        session.flush()

    if existing_product:
        stmt = (
            update(Product)
            .where(
                Product.id == existing_product.id,
                Product.quantity + product_in.quantity >= 0,
            )
            .values(
                quantity=Product.quantity + product_in.quantity,
                price_grosze=from_zloty_to_grosze(product_in.price),
                category_id=category.id,
            )
        )
        result = session.exec(stmt)
        if result.rowcount == 0:
            session.rollback()
            raise HTTPException(
                status_code=400,
                detail="Stock quantity cannot be negative",
            )
        session.refresh(existing_product)
        db_product = existing_product

        if product_in.quantity != 0:
            movement_type = (
                MovementType.RESTOCK
                if product_in.quantity > 0
                else MovementType.ADJUSTMENT
            )
            session.add(
                StockMovement(
                    product_id=db_product.id,
                    movement_type=movement_type,
                    quantity_delta=product_in.quantity,
                    quantity_after=db_product.quantity,
                )
            )
    else:
        normalized_sku = (
            product_in.sku.strip() if product_in.sku is not None else None
        ) or f"SKU-{uuid4().hex[:6].upper()}"
        db_product = Product(
            name=product_in.name,
            price_grosze=from_zloty_to_grosze(product_in.price),
            quantity=product_in.quantity,
            category_id=category.id,
            sku=normalized_sku,
        )
        session.add(db_product)
        try:
            session.flush()
        except IntegrityError as exc:
            session.rollback()
            raise HTTPException(
                status_code=409,
                detail="Product already exists",
            ) from exc

        session.add(
            StockMovement(
                product_id=db_product.id,
                movement_type=MovementType.INITIAL_STOCK,
                quantity_delta=product_in.quantity,
                quantity_after=product_in.quantity,
            )
        )

    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise HTTPException(
            status_code=409,
            detail="Product already exists",
        ) from exc
    except Exception:
        session.rollback()
        raise

    session.refresh(db_product)

    return db_product


def add_category(session: Session, category_in: CategoryCreate):
    """Add new category to the catalog."""
    statement = select(Category).where(Category.name == category_in.name)
    if session.exec(statement).first():
        raise HTTPException(status_code=409, detail="Category already exists")

    category = Category(name=category_in.name)
    session.add(category)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise HTTPException(
            status_code=409,
            detail="Category already exists",
        ) from exc
    session.refresh(category)
    return category


def update_product(session: Session, product_id: int, product_in):
    """Update an existing product in the catalog."""
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    data = product_in.model_dump(exclude_unset=True)

    if "category_name" in data:
        category_name = data.pop("category_name")
        statement = select(Category).where(Category.name == category_name)
        category = session.exec(statement).first()
        if not category:
            category = Category(name=category_name)
            session.add(category)
            session.flush()
        product.category_id = category.id

    if "price" in data:
        price = data.pop("price")
        product.price_grosze = from_zloty_to_grosze(price)

    for key, value in data.items():
        setattr(product, key, value)

    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise HTTPException(
            status_code=409,
            detail="Product with this name or SKU already exists",
        ) from exc

    session.refresh(product)
    return product


def adjust_stock(session: Session, product_id: int, adjustment):
    """Adjust stock quantity for a product."""
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    stmt = (
        update(Product)
        .where(
            Product.id == product_id,
            Product.quantity + adjustment.quantity_delta >= 0,
        )
        .values(quantity=Product.quantity + adjustment.quantity_delta)
    )
    result = session.exec(stmt)
    if result.rowcount == 0:
        session.rollback()
        raise HTTPException(
            status_code=400,
            detail="Stock quantity cannot be negative",
        )

    session.refresh(product)

    stock_movement = StockMovement(
        product_id=product.id,
        movement_type=MovementType.ADJUSTMENT,
        quantity_delta=adjustment.quantity_delta,
        quantity_after=product.quantity,
        reason=adjustment.reason,
    )
    session.add(stock_movement)

    try:
        session.commit()
    except Exception:
        session.rollback()
        raise

    session.refresh(product)
    return product


def get_products(
    session: Session,
    category_id: int | None = None,
    name: str | None = None,
    max_price: Decimal | None = None,
    status: str | None = None,
    include_inactive: bool = False,
):
    statement = select(Product)

    if category_id:
        statement = statement.where(Product.category_id == category_id)

    if name:
        statement = statement.where(Product.name.contains(name))

    if max_price is not None:
        statement = statement.where(
            Product.price_grosze <= from_zloty_to_grosze(max_price)
        )

    if status == "in_stock":
        statement = statement.where(Product.quantity > 0)
    elif status == "out_of_stock":
        statement = statement.where(Product.quantity <= 0)

    if not include_inactive:
        statement = statement.where(Product.is_active)

    return session.exec(statement).all()


def get_categories(session: Session):
    """Retrieve all categories from db."""
    return session.exec(select(Category)).all()


def delete_product(session: Session, product_id: int):
    """Delete a product without order or stock-movement history."""
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    has_order_items = session.exec(
        select(OrderItem).where(OrderItem.product_id == product_id)
    ).first()
    has_movements = session.exec(
        select(StockMovement).where(StockMovement.product_id == product_id)
    ).first()
    if has_order_items or has_movements:
        raise HTTPException(
            status_code=409,
            detail="Product has order or stock-movement history",
        )
    session.delete(product)
    session.commit()


def delete_category(session: Session, category_id: int):
    """Delete a category that contains no products."""
    category = session.get(Category, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    has_products = session.exec(
        select(Product).where(Product.category_id == category_id)
    ).first()
    if has_products:
        raise HTTPException(status_code=409, detail="Category contains products")
    session.delete(category)
    session.commit()
