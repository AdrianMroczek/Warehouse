import os

import pytest

os.environ.setdefault("WAREHOUSE_ENV_FILE", ".env.test")

from app.config import settings
from tests.pages.api_client import WarehouseApiClient


@pytest.fixture
def guest_api_client():
    client = WarehouseApiClient()
    yield client
    client.close()


@pytest.fixture
def api_client():
    client = WarehouseApiClient()
    if settings.warehouse_admin_email and settings.warehouse_admin_password:
        login_response = client.login(
            settings.warehouse_admin_email,
            settings.warehouse_admin_password,
        )
        assert login_response.ok, f"Admin login failed: {login_response.text}"
    yield client
    client.close()
