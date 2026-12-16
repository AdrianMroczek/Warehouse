from playwright.sync_api import expect

from tests.pages.api_enpoints import ApiEndpoints


def test_admin_security(page):
    api = ApiEndpoints(page.request)

    seed_response = page.request.post(api.api_seed())
    expect(seed_response).to_be_ok()

    before_response = page.request.get(api.api_get_products())
    expect(before_response).to_be_ok()
    products_before = before_response.json()

    reset_response = page.request.delete(api.api_reset())
    assert reset_response.status == 404

    after_response = page.request.get(api.api_get_products())
    expect(after_response).to_be_ok()
    products_after = after_response.json()

    assert products_before == products_after
