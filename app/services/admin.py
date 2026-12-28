from fastapi import HTTPException
from sqlmodel import Session, delete, select

from app.config import settings
from app.models import Category, Order, OrderItem, Product, StockMovement


def seed_database(session: Session):
    """Adds exemplary data to the database."""
    if session.exec(select(Category)).first():
        return {"message": "Database not empty. Seeding skipped"}

    cat_monitors = Category(name="Monitory")
    cat_laptopy = Category(name="Laptopy")
    cat_myszy = Category(name="Myszy")
    session.add_all([cat_monitors, cat_laptopy, cat_myszy])
    session.commit()

    session.refresh(cat_monitors)
    session.refresh(cat_laptopy)
    session.refresh(cat_myszy)

    p1 = Product(
        name="Lenovo Legion 27Q-10",
        price=799.99,
        quantity=20,
        category_id=cat_monitors.id,
    )
    p2 = Product(
        name="Samsung Odyssey G5",
        price=1799.99,
        quantity=15,
        category_id=cat_monitors.id,
    )
    p3 = Product(
        name="Logitech Lift", price=249.99, quantity=150, category_id=cat_myszy.id
    )
    p4 = Product(
        name="ASUS ROG Strix G16", price=4999.99, quantity=7, category_id=cat_laptopy.id
    )
    session.add_all([p1, p2, p3, p4])
    session.commit()

    return {"message": "Database seeding successful"}


def reset_database(session: Session):
    """Deletes all data from the database."""
    if not settings.warehouse_enable_reset:
        raise HTTPException(status_code=404, detail="Not found")
    session.exec(delete(StockMovement))
    session.exec(delete(OrderItem))
    session.exec(delete(Order))
    session.exec(delete(Product))
    session.exec(delete(Category))
    session.commit()
    return {"message": "Database reset successful"}
