def test_admin_security(api_client, guest_api_client):
    assert guest_api_client.seed().status_code == 401
    assert guest_api_client.reset().status_code == 401

    seed_response = api_client.seed()
    assert seed_response.ok
    before_response = api_client.get_products()
    assert before_response.ok
    products_before = before_response.json()

    reset_response = api_client.reset()
    assert reset_response.status_code == 404

    after_response = api_client.get_products()
    assert after_response.ok
    products_after = after_response.json()

    assert products_before == products_after
