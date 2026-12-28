from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from app.database import get_session
from app.services import orders as orders_service

router = APIRouter(tags=["Client"])


@router.post("/api/products/{product_id}/order")
def order_product(
    product_id: int,
    order_quantity: int = Query(gt=0),
    session: Session = Depends(get_session),
):
    """Order a product by its ID."""
    return orders_service.order_product(
        session=session,
        product_id=product_id,
        order_quantity=order_quantity,
    )
