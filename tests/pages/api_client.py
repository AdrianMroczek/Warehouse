from decimal import Decimal

import requests

from app.config import settings


class WarehouseApiClient:
    def __init__(self, base_url: str | None = None, timeout: float = 10.0):
        self.base_url = (base_url or settings.warehouse_base_url).rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()

    def _url(self, path: str) -> str:
        return f"{self.base_url}{path}"

    def register(self, email: str, password: str):
        return self.session.post(
            self._url("/api/auth/register"),
            json={"email": email, "password": password},
            timeout=self.timeout,
        )

    def login(self, email: str, password: str):
        response = self.session.post(
            self._url("/api/auth/login"),
            json={"email": email, "password": password},
            timeout=self.timeout,
        )
        if response.ok:
            token = response.json().get("access_token")
            if token:
                self.session.headers["Authorization"] = f"Bearer {token}"
        return response

    def logout(self):
        self.session.headers.pop("Authorization", None)

    def me(self):
        return self.session.get(self._url("/api/auth/me"), timeout=self.timeout)

    def get_my_orders(self):
        return self.session.get(self._url("/api/my/orders"), timeout=self.timeout)

    def get_my_order(self, order_id: int):
        return self.session.get(
            self._url(f"/api/my/orders/{order_id}"), timeout=self.timeout
        )

    def seed(self):
        response = self.session.post(self._url("/api/seed"), timeout=self.timeout)
        return response

    def reset(self):
        response = self.session.delete(self._url("/api/reset"), timeout=self.timeout)
        return response

    def get_products(self, **params):
        response = self.session.get(
            self._url("/api/products"), params=params, timeout=self.timeout
        )
        return response

    def get_categories(self):
        response = self.session.get(self._url("/api/categories"), timeout=self.timeout)
        return response

    def add_product(
        self,
        name: str,
        price: Decimal | str | float | int,
        quantity: int,
        category_name: str,
        sku: str | None = None,
    ):
        json = {
            "name": name,
            "price": str(price) if isinstance(price, Decimal) else price,
            "quantity": quantity,
            "category_name": category_name,
            "sku": sku,
        }
        response = self.session.post(
            self._url("/api/employee/products"), json=json, timeout=self.timeout
        )
        return response

    def add_category(self, name: str):
        json = {"name": name}
        response = self.session.post(
            self._url("/api/employee/categories"), json=json, timeout=self.timeout
        )
        return response

    def create_order(self, product_id: int, order_quantity: int):
        params = {"order_quantity": order_quantity}
        response = self.session.post(
            self._url(f"/api/products/{product_id}/order"),
            params=params,
            timeout=self.timeout,
        )
        return response

    def delete_product(self, product_id: int):
        return self.session.delete(
            self._url(f"/api/employee/products/{product_id}"), timeout=self.timeout
        )

    def delete_category(self, category_id: int):
        return self.session.delete(
            self._url(f"/api/employee/categories/{category_id}"),
            timeout=self.timeout,
        )

    def delete_order(self, order_id: int):
        return self.session.delete(
            self._url(f"/api/orders/{order_id}"), timeout=self.timeout
        )

    def delete_stock_movement(self, movement_id: int):
        return self.session.delete(
            self._url(f"/api/stock-movements/{movement_id}"), timeout=self.timeout
        )

    def delete_user(self, user_id: int):
        return self.session.delete(
            self._url(f"/api/admin/users/{user_id}"), timeout=self.timeout
        )

    def close(self):
        self.session.close()

    def get_orders(self):
        response = self.session.get(self._url("/api/orders"), timeout=self.timeout)
        return response

    def get_order(self, order_id: int):
        response = self.session.get(
            self._url(f"/api/orders/{order_id}"), timeout=self.timeout
        )
        return response

    def cancel_order(self, order_id: int):
        response = self.session.post(
            self._url(f"/api/orders/{order_id}/cancel"), timeout=self.timeout
        )
        return response

    def get_stock_movements(self, **params):
        response = self.session.get(
            self._url("/api/stock-movements"), params=params, timeout=self.timeout
        )
        return response

    def update_product(self, product_id: int, **fields):
        response = self.session.patch(
            self._url(f"/api/employee/products/{product_id}"),
            json=fields,
            timeout=self.timeout,
        )
        return response

    def adjust_stock(self, product_id: int, quantity_delta: int, reason: str):
        json = {"quantity_delta": quantity_delta, "reason": reason}
        response = self.session.post(
            self._url(f"/api/employee/products/{product_id}/adjust-stock"),
            json=json,
            timeout=self.timeout,
        )
        return response
