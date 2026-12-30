from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.database import get_session
from app.helper_tools.security import require_roles
from app.models import MovementType, UserRole
from app.schemas import (
    CategoryCreate,
    CategoryRead,
    OrderRead,
    ProductCreate,
    ProductRead,
    ProductUpdate,
    StockAdjustmentCreate,
    StockMovementRead,
)
from app.services import catalog as catalog_service
from app.services import orders as orders_service

router = APIRouter(tags=["Employee"])


@router.post(
    "/api/employee/products",
    response_model=ProductRead,
    dependencies=[Depends(require_roles(UserRole.EMPLOYEE, UserRole.ADMIN))],
)
def add_product(product_in: ProductCreate, session: Session = Depends(get_session)):
    """Add new product to the catalog."""
    return catalog_service.add_product(session=session, product_in=product_in)


@router.post(
    "/api/employee/categories",
    dependencies=[Depends(require_roles(UserRole.EMPLOYEE, UserRole.ADMIN))],
)
def add_category(category_in: CategoryCreate, session: Session = Depends(get_session)):
    """Add new category to the catalog."""
    return catalog_service.add_category(session=session, category_in=category_in)


@router.get("/api/products", response_model=list[ProductRead])
def get_products(
    session: Session = Depends(get_session),
    category_id: int | None = None,
    name: str | None = None,
    max_price: Decimal | None = None,
    include_inactive: bool = False,
    status: str | None = None,
):
    return catalog_service.get_products(
        session=session,
        category_id=category_id,
        name=name,
        max_price=max_price,
        include_inactive=include_inactive,
        status=status,
    )


@router.get("/api/categories", response_model=list[CategoryRead])
def get_categories(session: Session = Depends(get_session)):
    """Retrieve all categories from db."""
    return catalog_service.get_categories(session)


@router.get(
    "/api/orders",
    response_model=list[OrderRead],
    dependencies=[Depends(require_roles(UserRole.EMPLOYEE, UserRole.ADMIN))],
)
def get_orders(session: Session = Depends(get_session)):
    """Retrieve all orders from db."""
    return orders_service.get_orders(session)


@router.get(
    "/api/orders/{order_id}",
    response_model=OrderRead,
    dependencies=[Depends(require_roles(UserRole.EMPLOYEE, UserRole.ADMIN))],
)
def get_order(order_id: int, session: Session = Depends(get_session)):
    """Retrieve a specific order by its ID."""
    return orders_service.get_order(session=session, order_id=order_id)


@router.post(
    "/api/orders/{order_id}/cancel",
    response_model=OrderRead,
    dependencies=[Depends(require_roles(UserRole.EMPLOYEE, UserRole.ADMIN))],
)
def cancel_order(order_id: int, session: Session = Depends(get_session)):
    """Cancel a specific order by its ID."""
    return orders_service.cancel_order(session=session, order_id=order_id)


@router.get(
    "/api/stock-movements",
    response_model=list[StockMovementRead],
    dependencies=[Depends(require_roles(UserRole.EMPLOYEE, UserRole.ADMIN))],
)
def get_stock_movements(
    session: Session = Depends(get_session),
    product_id: int | None = None,
    movement_type: MovementType | None = None,
):
    """Retrieve all stock movements from db."""
    return orders_service.get_stock_movements(
        session=session,
        product_id=product_id,
        movement_type=movement_type,
    )


@router.patch(
    "/api/employee/products/{product_id}",
    response_model=ProductRead,
    dependencies=[Depends(require_roles(UserRole.EMPLOYEE, UserRole.ADMIN))],
)
def update_product(
    product_id: int,
    product_in: ProductUpdate,
    session: Session = Depends(get_session),
):
    """Update a specific product by its ID."""
    return catalog_service.update_product(
        session=session, product_id=product_id, product_in=product_in
    )


@router.post(
    "/api/employee/products/{product_id}/adjust-stock",
    response_model=ProductRead,
    dependencies=[Depends(require_roles(UserRole.EMPLOYEE, UserRole.ADMIN))],
)
def adjust_stock(
    product_id: int,
    adjustment: StockAdjustmentCreate,
    session: Session = Depends(get_session),
):
    """Adjust the stock of a specific product by its ID."""
    return catalog_service.adjust_stock(
        session=session,
        product_id=product_id,
        adjustment=adjustment,
    )


@router.delete(
    "/api/employee/products/{product_id}",
    status_code=204,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
def delete_product(product_id: int, session: Session = Depends(get_session)):
    """Delete a product without history (admin only)."""
    catalog_service.delete_product(session=session, product_id=product_id)


@router.delete(
    "/api/employee/categories/{category_id}",
    status_code=204,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
def delete_category(category_id: int, session: Session = Depends(get_session)):
    """Delete an empty category (admin only)."""
    catalog_service.delete_category(session=session, category_id=category_id)


@router.delete(
    "/api/orders/{order_id}",
    status_code=204,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
def delete_order(order_id: int, session: Session = Depends(get_session)):
    """Delete an order with items and movements (admin only)."""
    orders_service.delete_order(session=session, order_id=order_id)


@router.delete(
    "/api/stock-movements/{movement_id}",
    status_code=204,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
def delete_stock_movement(movement_id: int, session: Session = Depends(get_session)):
    """Delete a stock movement (admin only)."""
    orders_service.delete_stock_movement(session=session, movement_id=movement_id)
