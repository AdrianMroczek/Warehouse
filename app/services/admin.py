from fastapi import HTTPException
from sqlmodel import Session, delete, select

from app.config import settings
from app.models import (
    Category,
    Order,
    OrderItem,
    Product,
    StockMovement,
    User,
    UserRole,
)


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
        price_grosze=79999,
        quantity=20,
        category_id=cat_monitors.id,
        sku="MON_LEN_27Q_10",
    )
    p2 = Product(
        name="Samsung Odyssey G5",
        price_grosze=179999,
        quantity=15,
        category_id=cat_monitors.id,
        sku="MON_SAM_ODY_G5",
    )
    p3 = Product(
        name="Logitech Lift",
        price_grosze=24999,
        quantity=150,
        category_id=cat_myszy.id,
        sku="MYS_LOG_LIFT",
    )
    p4 = Product(
        name="ASUS ROG Strix G16",
        price_grosze=499999,
        quantity=7,
        category_id=cat_laptopy.id,
        sku="LAP_ASU_ROG_G16",
    )
    session.add_all([p1, p2, p3, p4])
    session.commit()

    return {"message": "Database seeding successful"}


def reset_database(session: Session):
    """Deletes all data from the database except admin accounts."""
    if not settings.warehouse_enable_reset:
        raise HTTPException(status_code=404, detail="Not found")
    session.exec(delete(StockMovement))
    session.exec(delete(OrderItem))
    session.exec(delete(Order))
    session.exec(delete(Product))
    session.exec(delete(Category))
    session.exec(delete(User).where(User.role != UserRole.ADMIN))
    session.commit()
    return {"message": "Database reset successful"}


def delete_user(session: Session, user_id: int):
    """Delete a non-admin user without orders."""
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.role == UserRole.ADMIN:
        raise HTTPException(status_code=409, detail="Admin users cannot be deleted")
    has_orders = session.exec(select(Order).where(Order.user_id == user_id)).first()
    if has_orders:
        raise HTTPException(status_code=409, detail="User has orders")
    session.delete(user)
    session.commit()
