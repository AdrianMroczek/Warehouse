from uuid import uuid4

import pytest
from playwright.sync_api import expect

from tests.pages.api_enpoints import ApiEndpoints


@pytest.mark.parametrize("order_quantity", [0, -1])
def test_order_non_positive(page, order_quantity):
    api = ApiEndpoints(page.request)
    responses = page.request.post(api.api_seed())
    expect(responses).to_be_ok()

    products_before = page.request.get(api.api_get_products()).json()
    product_id = products_before[0]["id"]
    product_quantity_before = products_before[0]["quantity"]

    response = page.request.post(
        api.api_create_order(product_id=product_id),
        params={"order_quantity": order_quantity},
    )
    assert response.status == 422

    products_after = page.request.get(api.api_get_products()).json()
    product_quantity_after = products_after[0]["quantity"]

    assert product_quantity_before == product_quantity_after


@pytest.mark.parametrize("product_name", ["", "   "])
def test_product_empty_name(page, product_name):
    api = ApiEndpoints(page.request)

    response = page.request.post(
        api.api_add_product(),
        data={
            "name": product_name,
            "price": 10.0,
            "quantity": 5,
            "category_name": "Test",
        },
    )

    assert response.status == 422


@pytest.mark.parametrize("category_name", ["", "   "])
def test_category_empty_name(page, category_name):
    api = ApiEndpoints(page.request)

    response = page.request.post(
        api.api_add_product(),
        data={
            "name": "Test Product",
            "price": 10.0,
            "quantity": 5,
            "category_name": category_name,
        },
    )

    assert response.status == 422


@pytest.mark.parametrize("price", [-0.01, -1])
def test_rejects_negative_price(page, price):
    api = ApiEndpoints(page.request)
    products_before = page.request.get(api.api_get_products()).json()

    response = page.request.post(
        api.api_add_product(),
        data={
            "name": "Invalid price product",
            "price": price,
            "quantity": 5,
            "category_name": "Test",
        },
    )

    assert response.status == 422
    products_after = page.request.get(api.api_get_products()).json()
    assert products_after == products_before


def test_accepts_zero_price(page):
    api = ApiEndpoints(page.request)

    response = page.request.post(
        api.api_add_product(),
        data={
            "name": "Zero price test product",
            "price": 0,
            "quantity": 1,
            "category_name": "Test",
        },
    )

    assert response.status == 200
    assert response.json()["price"] == 0


def test_filter_by_0_price(page):
    api = ApiEndpoints(page.request)
    page.request.post(api.api_seed())

    free_product_response = page.request.post(
        api.api_add_product(),
        data={
            "name": "Free product",
            "price": 0,
            "quantity": 1,
            "category_name": "Test",
        },
    )
    expect(free_product_response).to_be_ok()
    free_product_id = free_product_response.json()["id"]

    all_products = page.request.get(api.api_get_products()).json()
    expected_ids = {product["id"] for product in all_products if product["price"] <= 0}

    response = page.request.get(
        api.api_get_products(),
        params={"max_price": 0},
    )
    assert response.status == 200

    actual_ids = {product["id"] for product in response.json()}
    assert free_product_id in actual_ids
    assert actual_ids == expected_ids


def test_rejects_stock_correction_below_zero(page):
    api = ApiEndpoints(page.request)

    products_before = page.request.get(api.api_get_products()).json()
    product = next(product for product in products_before if product["quantity"] > 0)

    response = page.request.post(
        api.api_add_product(),
        data={
            "name": product["name"],
            "price": product["price"],
            "quantity": -(product["quantity"] + 1),
            "category_name": product["category"]["name"],
        },
    )

    products_after = page.request.get(api.api_get_products()).json()
    product_after = next(item for item in products_after if item["id"] == product["id"])

    assert response.status == 400
    assert product_after["quantity"] == product["quantity"]


@pytest.mark.parametrize("category_name", ["", "   "])
def test_rejects_empty_category_name(page, category_name):
    api = ApiEndpoints(page.request)

    categories_before = page.request.get(api.api_get_categories()).json()

    response = page.request.post(
        api.api_add_category(),
        data={"name": category_name},
    )

    assert response.status == 422

    categories_after = page.request.get(api.api_get_categories()).json()
    assert categories_after == categories_before


def test_rejects_duplicate_category(page):
    api = ApiEndpoints(page.request)
    category_name = f"Duplicate category {uuid4()}"

    first_response = page.request.post(
        api.api_add_category(),
        data={"name": category_name},
    )
    expect(first_response).to_be_ok()

    categories_before = page.request.get(api.api_get_categories()).json()
    duplicate_response = page.request.post(
        api.api_add_category(),
        data={"name": category_name},
    )
    categories_after = page.request.get(api.api_get_categories()).json()

    assert duplicate_response.status == 409
    assert categories_after == categories_before


def test_updates_existing_product_category_without_orphan(page):
    api = ApiEndpoints(page.request)
    product_name = f"Category update product {uuid4()}"
    original_category = f"Original category {uuid4()}"
    new_category = f"New category {uuid4()}"

    create_response = page.request.post(
        api.api_add_product(),
        data={
            "name": product_name,
            "price": 10.0,
            "quantity": 2,
            "category_name": original_category,
        },
    )
    expect(create_response).to_be_ok()
    product_id = create_response.json()["id"]

    update_response = page.request.post(
        api.api_add_product(),
        data={
            "name": product_name,
            "price": 12.5,
            "quantity": 3,
            "category_name": new_category,
        },
    )
    expect(update_response).to_be_ok()

    products = page.request.get(api.api_get_products()).json()
    updated_product = next(
        product for product in products if product["id"] == product_id
    )
    categories = page.request.get(api.api_get_categories()).json()
    created_category = next(
        category for category in categories if category["name"] == new_category
    )

    assert updated_product["price"] == 12.5
    assert updated_product["quantity"] == 5
    assert updated_product["category_id"] == created_category["id"]
    assert updated_product["category"]["id"] == created_category["id"]


def test_subtract_stock(page):
    api = ApiEndpoints(page.request)

    new_product_response = page.request.post(
        api.api_add_product(),
        data={
            "name": "Test product",
            "price": 10.0,
            "quantity": 5,
            "category_name": "Test",
        },
    )
    expect(new_product_response).to_be_ok()
    product_id = new_product_response.json()["id"]

    products_before = page.request.get(api.api_get_products()).json()
    quantity_before = next(
        product["quantity"]
        for product in products_before
        if product["id"] == product_id
    )

    response = page.request.post(
        api.api_add_product(),
        data={
            "name": "Test product",
            "price": 10.0,
            "quantity": -1,
            "category_name": "Test",
        },
    )

    products_after = page.request.get(api.api_get_products()).json()
    product_after = next(item for item in products_after if item["id"] == product_id)

    assert response.status == 200
    assert product_after["quantity"] == quantity_before - 1
