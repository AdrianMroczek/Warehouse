from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from app.database import get_session
from app.helper_tools.security import get_current_user, get_current_user_optional
from app.models import User
from app.schemas import OrderRead
from app.services import orders as orders_service

router = APIRouter(tags=["Client"])


@router.post("/api/products/{product_id}/order")
def order_product(
    product_id: int,
    order_quantity: int = Query(gt=0),
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional),
):
    """Order a product by its ID (as guest or authenticated customer)."""
    return orders_service.order_product(
        session=session,
        product_id=product_id,
        order_quantity=order_quantity,
        user_id=current_user.id if isinstance(current_user, User) else None,
    )


@router.get("/api/my/orders", response_model=list[OrderRead])
def get_my_orders(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Retrieve orders placed by the currently authenticated user."""
    return orders_service.get_my_orders(session=session, user_id=current_user.id)


@router.get("/api/my/orders/{order_id}", response_model=OrderRead)
def get_my_order(
    order_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Retrieve a specific order placed by the currently authenticated user."""
    return orders_service.get_my_order(
        session=session,
        order_id=order_id,
        user_id=current_user.id,
    )
