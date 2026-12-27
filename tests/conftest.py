import os

import pytest

os.environ.setdefault("WAREHOUSE_ENV_FILE", ".env.test")

from tests.pages.api_client import WarehouseApiClient


@pytest.fixture
def api_client():
    client = WarehouseApiClient()
    yield client
    client.close()
