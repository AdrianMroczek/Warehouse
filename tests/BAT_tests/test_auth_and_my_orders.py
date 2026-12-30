from playwright.sync_api import expect

from app.config import settings
from tests.pages.api_client import WarehouseApiClient
from tests.pages.auth_page import AuthPage
from tests.pages.catalog_page import CatalogPage
from tests.pages.my_orders_page import MyOrdersPage

CUSTOMER_EMAIL = "customer-ui@example.com"
CUSTOMER_PASSWORD = "password123"
OTHER_CUSTOMER_EMAIL = "other-customer@example.com"
OTHER_CUSTOMER_PASSWORD = "password456"

PRODUCT_NAME = "Auth UI Mouse"
PRODUCT_SKU = "AUTH_UI_MOUSE"
PRODUCT_CATEGORY = "Auth UI Test"
PRODUCT_UNIT_PRICE = "125.50"
PRODUCT_INITIAL_STOCK = 10
ORDER_QUANTITY = 2
ORDER_TOTAL = "251.00"


def test_01_register_customer_and_auto_login(page):
    auth = AuthPage(page)
    auth.goto_register()
    auth.register(CUSTOMER_EMAIL, CUSTOMER_PASSWORD)

    expect(page).to_have_url(f"{settings.warehouse_base_url.rstrip('/')}/")
    auth.check_logged_in(CUSTOMER_EMAIL, "customer")
    assert auth.get_stored_token() is not None


def test_02_register_duplicate_email_shows_error(page):
    auth = AuthPage(page)
    auth.goto_register()
    auth.register(CUSTOMER_EMAIL, CUSTOMER_PASSWORD)

    auth.check_status_contains("Email already registered")


def test_03_my_orders_empty_state_for_new_customer(page):
    auth = AuthPage(page)
    orders_page = MyOrdersPage(page)

    auth.goto_login()
    auth.login(CUSTOMER_EMAIL, CUSTOMER_PASSWORD)
    expect(page).to_have_url(f"{settings.warehouse_base_url.rstrip('/')}/")
    auth.check_logged_in(CUSTOMER_EMAIL, "customer")

    orders_page.goto()
    orders_page.check_empty_state_visible()


def test_04_logout_clears_token_and_blocks_my_orders(page):
    auth = AuthPage(page)
    orders_page = MyOrdersPage(page)

    auth.goto_login()
    auth.login(CUSTOMER_EMAIL, CUSTOMER_PASSWORD)
    expect(page).to_have_url(f"{settings.warehouse_base_url.rstrip('/')}/")
    auth.check_logged_in(CUSTOMER_EMAIL, "customer")

    auth.logout()
    expect(page).to_have_url(f"{settings.warehouse_base_url.rstrip('/')}/")
    auth.check_logged_out()
    assert auth.get_stored_token() is None

    orders_page.goto()
    orders_page.check_auth_prompt_visible()


def test_05_login_rejects_wrong_password_then_accepts_valid(page):
    auth = AuthPage(page)
    auth.goto_login()
    auth.login(CUSTOMER_EMAIL, "wrong-password")

    auth.check_status_contains("Invalid email or password")
    assert auth.get_stored_token() is None

    auth.login(CUSTOMER_EMAIL, CUSTOMER_PASSWORD)
    expect(page).to_have_url(f"{settings.warehouse_base_url.rstrip('/')}/")
    auth.check_logged_in(CUSTOMER_EMAIL, "customer")


def test_06_logged_in_order_visible_in_my_orders_with_details(page, api_client):
    add_response = api_client.add_product(
        name=PRODUCT_NAME,
        price=PRODUCT_UNIT_PRICE,
        quantity=PRODUCT_INITIAL_STOCK,
        category_name=PRODUCT_CATEGORY,
        sku=PRODUCT_SKU,
    )
    assert add_response.status_code == 200

    auth = AuthPage(page)
    catalog = CatalogPage(page)
    orders_page = MyOrdersPage(page)

    auth.goto_login()
    auth.login(CUSTOMER_EMAIL, CUSTOMER_PASSWORD)
    expect(page).to_have_url(f"{settings.warehouse_base_url.rstrip('/')}/")
    auth.check_logged_in(CUSTOMER_EMAIL, "customer")

    catalog.set_name_filter(PRODUCT_NAME)
    catalog.apply_filter()
    catalog.order_product(PRODUCT_NAME, ORDER_QUANTITY)
    auth.check_status_contains(f"Sukces: Ordered {PRODUCT_NAME}")

    client = WarehouseApiClient()
    try:
        login_response = client.login(CUSTOMER_EMAIL, CUSTOMER_PASSWORD)
        assert login_response.ok
        my_orders_response = client.get_my_orders()
        assert my_orders_response.ok
        my_orders = my_orders_response.json()
        assert len(my_orders) == 1
        order_id = my_orders[0]["id"]
    finally:
        client.close()

    orders_page.goto()
    orders_page.check_order_in_list(order_id, f"{ORDER_TOTAL} zł")
    orders_page.open_order_details(order_id)
    orders_page.check_detail_item(
        product_name=PRODUCT_NAME,
        sku=PRODUCT_SKU,
        quantity=ORDER_QUANTITY,
        unit_price=PRODUCT_UNIT_PRICE,
        line_total=ORDER_TOTAL,
    )
    orders_page.close_details()


def test_07_guest_order_not_visible_in_customer_orders(guest_api_client):
    products_response = guest_api_client.get_products(name=PRODUCT_NAME)
    assert products_response.ok
    product_id = products_response.json()[0]["id"]

    guest_order_response = guest_api_client.create_order(
        product_id=product_id,
        order_quantity=1,
    )
    assert guest_order_response.ok
    guest_order_id = guest_order_response.json()["order_id"]

    customer_client = WarehouseApiClient()
    try:
        assert customer_client.login(CUSTOMER_EMAIL, CUSTOMER_PASSWORD).ok
        my_orders_response = customer_client.get_my_orders()
        assert my_orders_response.ok
        customer_order_ids = {order["id"] for order in my_orders_response.json()}
        assert guest_order_id not in customer_order_ids
    finally:
        customer_client.close()


def test_08_other_customer_cannot_access_foreign_order():
    first_client = WarehouseApiClient()
    second_client = WarehouseApiClient()
    try:
        assert first_client.login(CUSTOMER_EMAIL, CUSTOMER_PASSWORD).ok
        first_orders_response = first_client.get_my_orders()
        assert first_orders_response.ok
        first_order_id = first_orders_response.json()[0]["id"]

        register_response = second_client.register(
            OTHER_CUSTOMER_EMAIL, OTHER_CUSTOMER_PASSWORD
        )
        assert register_response.status_code == 201
        assert second_client.login(OTHER_CUSTOMER_EMAIL, OTHER_CUSTOMER_PASSWORD).ok

        foreign_order_response = second_client.get_my_order(first_order_id)
        assert foreign_order_response.status_code == 404
    finally:
        first_client.close()
        second_client.close()
