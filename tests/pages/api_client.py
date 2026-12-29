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
