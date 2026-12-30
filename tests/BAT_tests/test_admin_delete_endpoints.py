from uuid import uuid4

from tests.pages.api_client import WarehouseApiClient


def test_admin_delete_endpoints_cleanup_flow(api_client, guest_api_client):
    run_id = uuid4().hex[:4]
    product_name = f"Delete Endpoint Product {run_id}"
    category_name = f"Delete Endpoint Category {run_id}"
    customer_email = f"delete-endpoint-{run_id}@example.com"
    customer_password = "delete-endpoint-password"

    add_response = api_client.add_product(
        name=product_name,
        price="10.00",
        quantity=5,
        category_name=category_name,
        sku=f"DELETE_ENDPOINT_{run_id.upper()}",
    )
    assert add_response.status_code == 200
    product = add_response.json()
    product_id = product["id"]
    category_id = product["category_id"]

    customer_client = WarehouseApiClient()
    try:
        register_response = customer_client.register(customer_email, customer_password)
        assert register_response.status_code == 201
        customer_id = register_response.json()["id"]
        assert customer_client.login(customer_email, customer_password).ok

        # Delete endpoints are admin-only.
        assert guest_api_client.delete_product(product_id).status_code == 401
        assert customer_client.delete_product(product_id).status_code == 403

        order_response = customer_client.create_order(
            product_id=product_id, order_quantity=2
        )
        assert order_response.ok
        order_id = order_response.json()["order_id"]

        # History blocks product, category and user deletion.
        assert api_client.delete_product(product_id).status_code == 409
        assert api_client.delete_category(category_id).status_code == 409
        assert api_client.delete_user(customer_id).status_code == 409

        # Deleting the order removes its items and order movements,
        # but the initial-stock movement still blocks product deletion.
        assert api_client.delete_order(order_id).status_code == 204
        assert api_client.get_order(order_id).status_code == 404
        assert api_client.delete_product(product_id).status_code == 409

        movements_response = api_client.get_stock_movements(product_id=product_id)
        assert movements_response.ok
        movements = movements_response.json()
        assert len(movements) == 1
        assert movements[0]["movement_type"] == "initial_stock"

        assert api_client.delete_stock_movement(movements[0]["id"]).status_code == 204
        assert api_client.delete_product(product_id).status_code == 204
        assert api_client.delete_category(category_id).status_code == 204
        assert api_client.delete_user(customer_id).status_code == 204

        products_response = api_client.get_products(
            name=product_name, include_inactive="true"
        )
        assert products_response.ok
        assert products_response.json() == []
        categories_response = api_client.get_categories()
        assert categories_response.ok
        assert category_name not in {
            category["name"] for category in categories_response.json()
        }
    finally:
        customer_client.close()


def test_admin_delete_endpoints_return_404_for_missing_ids(api_client):
    missing_id = 999_999_999

    assert api_client.delete_product(missing_id).status_code == 404
    assert api_client.delete_category(missing_id).status_code == 404
    assert api_client.delete_order(missing_id).status_code == 404
    assert api_client.delete_stock_movement(missing_id).status_code == 404
    assert api_client.delete_user(missing_id).status_code == 404
