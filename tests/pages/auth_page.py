from playwright.sync_api import expect

from app.config import settings


class AuthPage:
    TOKEN_STORAGE_KEY = "warehouse_access_token"

    def __init__(self, page):
        self.page = page

        self.login_email = page.locator("#loginEmail")
        self.login_password = page.locator("#loginPassword")
        self.login_submit = page.locator("#loginSubmit")

        self.register_email = page.locator("#registerEmail")
        self.register_password = page.locator("#registerPassword")
        self.register_password_confirm = page.locator("#registerPasswordConfirm")
        self.register_submit = page.locator("#registerSubmit")

        self.nav_guest = page.locator("#navGuest")
        self.nav_user = page.locator("#navUser")
        self.nav_user_email = page.locator("#navUserEmail")
        self.nav_user_role = page.locator("#navUserRole")
        self.nav_my_orders = page.locator("#navMyOrders")
        self.logout_button = page.locator("#logoutBtn")

        self.status_message = page.locator("#statusMessage")

    def goto_login(self):
        self.page.goto(f"{settings.warehouse_base_url}/login")
        expect(self.page).to_have_title("Logowanie - Warehouse System")

    def goto_register(self):
        self.page.goto(f"{settings.warehouse_base_url}/register")
        expect(self.page).to_have_title("Rejestracja - Warehouse System")

    def login(self, email: str, password: str):
        self.login_email.fill(email)
        self.login_password.fill(password)
        self.login_submit.click()

    def register(self, email: str, password: str, password_confirm: str | None = None):
        confirm = password if password_confirm is None else password_confirm
        self.register_email.fill(email)
        self.register_password.fill(password)
        self.register_password_confirm.fill(confirm)
        self.register_submit.click()

    def logout(self):
        self.logout_button.click()

    def get_stored_token(self) -> str | None:
        return self.page.evaluate(
            "(key) => localStorage.getItem(key)", self.TOKEN_STORAGE_KEY
        )

    def check_logged_in(self, expected_email: str, expected_role: str = "customer"):
        expect(self.nav_user).to_be_visible()
        expect(self.nav_guest).to_be_hidden()
        expect(self.nav_my_orders).to_be_visible()
        expect(self.nav_user_email).to_have_text(expected_email)
        expect(self.nav_user_role).to_have_text(expected_role)

    def check_logged_out(self):
        expect(self.nav_guest).to_be_visible()
        expect(self.nav_user).to_be_hidden()
        expect(self.nav_my_orders).to_be_hidden()

    def check_status_contains(self, expected_text: str):
        expect(self.status_message).to_be_visible()
        expect(self.status_message).to_contain_text(expected_text)
