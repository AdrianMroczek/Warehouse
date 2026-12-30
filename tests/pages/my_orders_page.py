from playwright.sync_api import expect

from app.config import settings


class MyOrdersPage:
    def __init__(self, page):
        self.page = page

        self.auth_prompt = page.locator("#ordersAuthPrompt")
        self.empty_state = page.locator("#ordersEmpty")
        self.orders_card = page.locator("#ordersCard")
        self.orders_table_body = page.locator("#ordersTableBody")

        self.details_card = page.locator("#orderDetailsCard")
        self.details_title = page.locator("#orderDetailsTitle")
        self.details_meta = page.locator("#orderDetailsMeta")
        self.details_body = page.locator("#orderDetailsBody")
        self.close_details_button = page.locator("#closeOrderDetails")

    def goto(self):
        self.page.goto(f"{settings.warehouse_base_url}/my-orders")
        expect(self.page).to_have_title("Moje zamówienia - Warehouse System")

    def check_auth_prompt_visible(self):
        expect(self.auth_prompt).to_be_visible()
        expect(self.orders_card).to_be_hidden()

    def check_empty_state_visible(self):
        expect(self.empty_state).to_be_visible()
        expect(self.orders_card).to_be_hidden()

    def check_order_in_list(self, order_id: int, expected_total: str):
        row = self.orders_table_body.locator("tr").filter(has_text=f"#{order_id}")
        expect(row).to_have_count(1)
        expect(row.locator("td").nth(3)).to_contain_text(expected_total)

    def open_order_details(self, order_id: int):
        button = self.orders_table_body.locator(
            f".order-details-btn[data-order-id='{order_id}']"
        )
        button.click()
        expect(self.details_card).to_be_visible()
        expect(self.details_title).to_contain_text(f"#{order_id}")

    def check_detail_item(
        self,
        product_name: str,
        sku: str,
        quantity: int,
        unit_price: str,
        line_total: str,
    ):
        row = self.details_body.locator("tr").filter(has_text=product_name)
        expect(row).to_have_count(1)
        expect(row.locator("td").nth(0)).to_have_text(product_name)
        expect(row.locator("td").nth(1)).to_have_text(sku)
        expect(row.locator("td").nth(2)).to_have_text(str(quantity))
        expect(row.locator("td").nth(3)).to_have_text(f"{unit_price} zł")
        expect(row.locator("td").nth(4)).to_have_text(f"{line_total} zł")

    def close_details(self):
        self.close_details_button.click()
        expect(self.details_card).to_be_hidden()
