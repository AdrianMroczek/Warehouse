from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.orm import selectinload
from sqlmodel import Session, delete, select

from app.models import (
    MovementType,
    Order,
    OrderItem,
    OrderStatus,
    Product,
    StockMovement,
)


def order_product(
    session: Session,
    product_id: int,
    order_quantity: int,
    user_id: int | None = None,
):
    """Order a product by its ID."""
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if not product.is_active:
        raise HTTPException(status_code=409, detail="Product is inactive")
    if product.quantity <= 0:
        raise HTTPException(status_code=400, detail="Out of stock")
    stmt = (
        update(Product)
        .where(Product.id == product_id, Product.quantity >= order_quantity)
        .values(quantity=Product.quantity - order_quantity)
    )
    result = session.exec(stmt)
    if result.rowcount == 0:
        raise HTTPException(status_code=400, detail="Insufficient stock available")
    session.refresh(product)
    unit_price_grosze = product.price_grosze
    remaining = product.quantity

    order = Order(
        status=OrderStatus.CREATED,
        total_amount_grosze=unit_price_grosze * order_quantity,
        user_id=user_id,
    )
    session.add(order)
    session.flush()

    order_item = OrderItem(
        order_id=order.id,
        product_id=product.id,
        quantity=order_quantity,
        unit_price_grosze=unit_price_grosze,
    )
    movement = StockMovement(
        product_id=product.id,
        order_id=order.id,
        movement_type=MovementType.ORDER,
        quantity_delta=-order_quantity,
        quantity_after=remaining,
    )
    product_name = product.name
    order_id = order.id
    session.add_all([order_item, movement])
    try:
        session.commit()
    except Exception:
        session.rollback()
        raise
    return {
        "message": f"Ordered {product_name}",
        "remaining": remaining,
        "order_id": order_id,
    }


def get_orders(session: Session):
    """Retrieve all orders from db."""
    return session.exec(
        select(Order).options(selectinload(Order.items).selectinload(OrderItem.product))
    ).all()


def get_order(session: Session, order_id: int):
    """Retrieve a specific order by its ID."""
    order = session.exec(
        select(Order)
        .where(Order.id == order_id)
        .options(selectinload(Order.items).selectinload(OrderItem.product))
    ).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


def get_my_orders(session: Session, user_id: int):
    """Retrieve all orders belonging to a specific user."""
    return session.exec(
        select(Order)
        .where(Order.user_id == user_id)
        .options(selectinload(Order.items).selectinload(OrderItem.product))
    ).all()


def get_my_order(session: Session, order_id: int, user_id: int):
    """Retrieve a specific order belonging to a user."""
    order = session.exec(
        select(Order)
        .where(Order.id == order_id, Order.user_id == user_id)
        .options(selectinload(Order.items).selectinload(OrderItem.product))
    ).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


def cancel_order(session: Session, order_id: int):
    """Cancel a specific order by its ID."""
    order = session.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    stmt = (
        update(Order)
        .where(Order.id == order_id, Order.status != OrderStatus.CANCELLED)
        .values(status=OrderStatus.CANCELLED)
    )
    result = session.exec(stmt)
    if result.rowcount == 0:
        raise HTTPException(status_code=409, detail="Failed to cancel the order")
    movement_type = MovementType.ORDER_CANCEL
    for item in order.items:
        session.exec(
            update(Product)
            .where(Product.id == item.product_id)
            .values(quantity=Product.quantity + item.quantity)
        )
        product = session.get(Product, item.product_id)
        session.refresh(product)
        movement = StockMovement(
            product_id=item.product_id,
            order_id=order.id,
            movement_type=movement_type,
            quantity_delta=item.quantity,
            quantity_after=product.quantity,
        )
        session.add(movement)
    try:
        session.commit()
    except Exception:
        session.rollback()
        raise
    session.refresh(order)
    return order


def get_stock_movements(
    session: Session,
    product_id: int | None = None,
    movement_type: MovementType | None = None,
):
    """Retrieve all stock movements from db."""
    query = select(StockMovement)
    if product_id is not None:
        query = query.where(StockMovement.product_id == product_id)
    if movement_type is not None:
        query = query.where(StockMovement.movement_type == movement_type)
    return session.exec(query).all()


def delete_order(session: Session, order_id: int):
    """Delete an order with its items and stock movements.

    This is a data-cleanup operation: it does not restore stock. Use
    cancel_order for the business operation that returns items to stock.
    """
    order = session.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    session.exec(delete(StockMovement).where(StockMovement.order_id == order_id))
    session.exec(delete(OrderItem).where(OrderItem.order_id == order_id))
    session.delete(order)
    session.commit()


def delete_stock_movement(session: Session, movement_id: int):
    """Delete a single stock movement by ID."""
    movement = session.get(StockMovement, movement_id)
    if not movement:
        raise HTTPException(status_code=404, detail="Stock movement not found")
    session.delete(movement)
    session.commit()
