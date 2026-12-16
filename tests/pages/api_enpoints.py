from app.config import settings


class ApiEndpoints:
    def __init__(self, request):
        self.request = request
        self.base_url = settings.warehouse_base_url.rstrip("/")

    ### Admin API endpoints ###
    def api_seed(self):
        return f"{self.base_url}/api/seed"

    def api_reset(self):
        return f"{self.base_url}/api/reset"

    ### Employee API endpoints ###
    def api_get_products(self):
        return f"{self.base_url}/api/products"

    def api_get_categories(self):
        return f"{self.base_url}/api/categories"

    def api_add_product(self):
        return f"{self.base_url}/api/employee/products"

    def api_add_category(self):
        return f"{self.base_url}/api/employee/categories"

    ### Customer API endpoints ###
    def api_create_order(self, product_id: int) -> str:
        return f"{self.base_url}/api/products/{product_id}/order"
