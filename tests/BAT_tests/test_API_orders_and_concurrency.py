from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlmodel import Session, SQLModel, create_engine, select

from app.main_warehouse import order_product
from app.models import Category, Order, OrderItem, Product, StockMovement
from tests.pages.api_client import WarehouseApiClient


def test_price_changed_after_order(api_client):
    add_response = api_client.add_product(
        name="Price change",
        price=100,
        quantity=5,
        category_name="Orders Test",
    )
    assert add_response.status_code == 200
    product_id = add_response.json()["id"]

    order_response = api_client.create_order(
        product_id=product_id,
        order_quantity=2,
    )
    assert order_response.status_code == 200
    order_id = order_response.json()["order_id"]
    assert order_response.json()["remaining"] == 3

    products = api_client.get_products().json()
    product_after_order = next(p for p in products if p["id"] == product_id)
    assert product_after_order["quantity"] == 3

    update_price_response = api_client.add_product(
        name="Price change",
        price=250,
        quantity=0,
        category_name="Orders Test",
    )
    assert update_price_response.status_code == 200

    get_order_response = api_client.get_order(order_id)
    assert get_order_response.status_code == 200
    order = get_order_response.json()
    assert order["status"] == "created"
    assert order["total_amount"] == "200.00"
    assert len(order["items"]) == 1
    assert order["items"][0]["unit_price"] == "100.00"
    assert order["items"][0]["quantity"] == 2

    movements_response = api_client.get_stock_movements(product_id=product_id)
    assert movements_response.status_code == 200
    movements = movements_response.json()
    assert [
        (m["movement_type"], m["quantity_delta"], m["quantity_after"])
        for m in movements
    ] == [
        ("initial_stock", 5, 5),
        ("order", -2, 3),
    ]


def test_cancel_order_restores_stock_and_records_movement(api_client):
    add_response = api_client.add_product(
        name="Cancel order product",
        price=50,
        quantity=4,
        category_name="Orders Test",
    )
    assert add_response.status_code == 200
    product_id = add_response.json()["id"]

    order_response = api_client.create_order(product_id=product_id, order_quantity=2)
    assert order_response.status_code == 200
    order_id = order_response.json()["order_id"]
    assert order_response.json()["remaining"] == 2

    cancel_response = api_client.cancel_order(order_id)
    assert cancel_response.status_code == 200
    assert cancel_response.json()["status"] == "cancelled"

    products = api_client.get_products().json()
    product_after_cancel = next(p for p in products if p["id"] == product_id)
    assert product_after_cancel["quantity"] == 4

    second_cancel_response = api_client.cancel_order(order_id)
    assert second_cancel_response.status_code == 409

    products_after_second = api_client.get_products().json()
    product_after_second = next(
        p for p in products_after_second if p["id"] == product_id
    )
    assert product_after_second["quantity"] == 4

    missing_cancel_response = api_client.cancel_order(999999)
    assert missing_cancel_response.status_code == 404

    movements_response = api_client.get_stock_movements(
        product_id=product_id, movement_type="order_cancel"
    )
    assert movements_response.status_code == 200
    cancel_movements = movements_response.json()
    assert len(cancel_movements) == 1
    assert cancel_movements[0]["order_id"] == order_id
    assert cancel_movements[0]["quantity_delta"] == 2
    assert cancel_movements[0]["quantity_after"] == 4


def test_concurrent_orders_do_not_oversell(api_client):
    initial_stock = 5
    parallel_requests = 10

    add_response = api_client.add_product(
        name="Concurrent order product",
        price=100,
        quantity=initial_stock,
        category_name="Orders Test",
    )
    assert add_response.status_code == 200
    product_id = add_response.json()["id"]

    def place_order(_):
        client = WarehouseApiClient()
        try:
            response = client.create_order(product_id=product_id, order_quantity=1)
            return response.status_code, response.json()
        finally:
            client.close()

    with ThreadPoolExecutor(max_workers=parallel_requests) as executor:
        results = list(executor.map(place_order, range(parallel_requests)))

    status_codes = [status for status, _ in results]
    assert status_codes.count(200) == initial_stock
    assert status_codes.count(400) == parallel_requests - initial_stock

    products = api_client.get_products().json()
    product_after = next(p for p in products if p["id"] == product_id)
    assert product_after["quantity"] == 0

    movements = api_client.get_stock_movements(
        product_id=product_id, movement_type="order"
    ).json()
    assert len(movements) == initial_stock

    orders = api_client.get_orders().json()
    product_orders = [
        o
        for o in orders
        if any(item["product_id"] == product_id for item in o["items"])
    ]
    assert len(product_orders) == initial_stock


def test_order_rolls_back_on_commit_error(tmp_path, monkeypatch):
    db_path = tmp_path / "rollback_test.db"
    test_engine = create_engine(f"sqlite:///{db_path}")
    SQLModel.metadata.create_all(test_engine)

    with Session(test_engine) as session:
        category = Category(name="Rollback Category")
        session.add(category)
        session.flush()

        product = Product(
            name="Rollback Product",
            price_grosze=10000,
            quantity=5,
            category_id=category.id,
            sku="ROLLBACK-SKU",
        )
        session.add(product)
        session.commit()
        session.refresh(product)
        product_id = product.id

    with Session(test_engine) as session:

        def failing_commit():
            raise RuntimeError("Simulated commit failure")

        monkeypatch.setattr(session, "commit", failing_commit)

        with pytest.raises(RuntimeError, match="Simulated commit failure"):
            order_product(product_id=product_id, order_quantity=2, session=session)

    with Session(test_engine) as verify_session:
        product_after = verify_session.get(Product, product_id)
        assert product_after.quantity == 5
        assert verify_session.exec(select(Order)).all() == []
        assert verify_session.exec(select(OrderItem)).all() == []
        assert verify_session.exec(select(StockMovement)).all() == []

    test_engine.dispose()


def test_order_price_precision_with_grosze(api_client):
    add_response = api_client.add_product(
        name="Precision test product",
        price="0.10",
        quantity=5,
        category_name="Orders Test",
    )
    assert add_response.status_code == 200
    assert add_response.json()["price"] == "0.10"
    product_id = add_response.json()["id"]

    order_response = api_client.create_order(product_id=product_id, order_quantity=3)
    assert order_response.status_code == 200
    order_id = order_response.json()["order_id"]

    order = api_client.get_order(order_id).json()
    assert order["items"][0]["unit_price"] == "0.10"
    assert order["total_amount"] == "0.30"
