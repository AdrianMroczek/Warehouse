from decimal import Decimal

import pytest


@pytest.mark.parametrize("order_quantity", [0, -1])
def test_order_non_positive(api_client, order_quantity):
    response = api_client.seed()
    assert response.ok

    products_before = api_client.get_products().json()
    product_id = products_before[0]["id"]
    product_quantity_before = products_before[0]["quantity"]

    response = api_client.create_order(
        product_id=product_id, order_quantity=order_quantity
    )
    assert response.status_code == 422

    products_after = api_client.get_products().json()
    product_quantity_after = products_after[0]["quantity"]

    assert product_quantity_before == product_quantity_after


@pytest.mark.parametrize("product_name", ["", "   "])
def test_product_empty_name(api_client, product_name):

    response = api_client.add_product(
        name=product_name,
        price=10.0,
        quantity=5,
        category_name="Test",
    )

    assert response.status_code == 422


@pytest.mark.parametrize("category_name", ["", "   "])
def test_category_empty_name(api_client, category_name):

    response = api_client.add_product(
        name="Test Product",
        price=10.0,
        quantity=5,
        category_name=category_name,
    )

    assert response.status_code == 422


@pytest.mark.parametrize("price", [-0.01, -1])
def test_rejects_negative_price(api_client, price):
    products_before = api_client.get_products().json()

    response = api_client.add_product(
        name="Invalid price product",
        price=price,
        quantity=5,
        category_name="Test",
    )

    assert response.status_code == 422
    products_after = api_client.get_products().json()
    assert products_after == products_before


def test_accepts_zero_price(api_client):

    response = api_client.add_product(
        name="Zero price test product",
        price=0,
        quantity=1,
        category_name="Test",
    )

    assert response.status_code == 200
    assert Decimal(response.json()["price"]) == Decimal("0.00")


def test_filter_by_0_price(api_client):
    api_client.seed()

    free_product_response = api_client.add_product(
        name="Free product",
        price=0,
        quantity=1,
        category_name="Test",
    )
    assert free_product_response.status_code == 200
    free_product_id = free_product_response.json()["id"]

    all_products = api_client.get_products().json()
    expected_ids = {
        product["id"]
        for product in all_products
        if Decimal(product["price"]) <= Decimal("0")
    }

    response = api_client.get_products(max_price=0)
    assert response.status_code == 200

    actual_ids = {product["id"] for product in response.json()}
    assert free_product_id in actual_ids
    assert actual_ids == expected_ids


def test_rejects_stock_correction_below_zero(api_client):
    products_before = api_client.get_products().json()
    product = next(product for product in products_before if product["quantity"] > 0)

    response = api_client.add_product(
        name=product["name"],
        price=product["price"],
        quantity=-(product["quantity"] + 1),
        category_name=product["category"]["name"],
    )

    products_after = api_client.get_products().json()
    product_after = next(item for item in products_after if item["id"] == product["id"])

    assert response.status_code == 400
    assert product_after["quantity"] == product["quantity"]


@pytest.mark.parametrize("category_name", ["", "   "])
def test_rejects_empty_category_name(api_client, category_name):

    categories_before = api_client.get_categories().json()

    response = api_client.add_category(
        name=category_name,
    )

    assert response.status_code == 422

    categories_after = api_client.get_categories().json()
    assert categories_after == categories_before


def test_rejects_duplicate_category(api_client):
    category_name = "Duplicate category"

    first_response = api_client.add_category(
        name=category_name,
    )
    assert first_response.ok

    categories_before = api_client.get_categories().json()
    duplicate_response = api_client.add_category(
        name=category_name,
    )
    categories_after = api_client.get_categories().json()

    assert duplicate_response.status_code == 409
    assert categories_after == categories_before


def test_updates_existing_product_category_without_orphan(api_client):
    product_name = "Category update product"
    original_category = "Original category"
    new_category = "New category"

    create_response = api_client.add_product(
        name=product_name,
        price=10.0,
        quantity=2,
        category_name=original_category,
    )
    assert create_response.ok
    product_id = create_response.json()["id"]

    update_response = api_client.add_product(
        name=product_name,
        price=12.5,
        quantity=3,
        category_name=new_category,
    )
    assert update_response.ok

    products = api_client.get_products().json()
    updated_product = next(
        product for product in products if product["id"] == product_id
    )
    categories = api_client.get_categories().json()
    created_category = next(
        category for category in categories if category["name"] == new_category
    )

    assert updated_product["price"] == "12.50"
    assert updated_product["quantity"] == 5
    assert updated_product["category_id"] == created_category["id"]
    assert updated_product["category"]["id"] == created_category["id"]


def test_subtract_stock(api_client):

    new_product_response = api_client.add_product(
        name="Test product",
        price=10.0,
        quantity=5,
        category_name="Test",
    )
    assert new_product_response.ok
    product_id = new_product_response.json()["id"]

    products_before = api_client.get_products().json()
    quantity_before = next(
        product["quantity"]
        for product in products_before
        if product["id"] == product_id
    )

    response = api_client.add_product(
        name="Test product",
        price=10.0,
        quantity=-1,
        category_name="Test",
    )

    products_after = api_client.get_products().json()
    product_after = next(item for item in products_after if item["id"] == product_id)

    assert response.status_code == 200
    assert product_after["quantity"] == quantity_before - 1
