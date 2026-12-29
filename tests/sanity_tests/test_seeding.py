def test_api_seed(api_client):
    # Seed the database
    response = api_client.seed()
    assert response.ok


def test_check_seeded_categories(api_client):

    expected_categories = [
        {"id": 1, "name": "Monitory"},
        {"id": 2, "name": "Laptopy"},
        {"id": 3, "name": "Myszy"},
    ]
    # Check if the seeded data is present
    response = api_client.get_categories()
    assert response.ok

    actual_categories = response.json()

    assert actual_categories == expected_categories


def test_check_seeded_products(api_client):

    expected_products = [
        {
            "id": 1,
            "name": "Lenovo Legion 27Q-10",
            "price": "799.99",
            "quantity": 20,
            "category_id": 1,
            "category": {"id": 1, "name": "Monitory"},
            "sku": "MON_LEN_27Q_10",
            "is_active": True,
        },
        {
            "id": 2,
            "name": "Samsung Odyssey G5",
            "price": "1799.99",
            "quantity": 15,
            "category_id": 1,
            "category": {"id": 1, "name": "Monitory"},
            "sku": "MON_SAM_ODY_G5",
            "is_active": True,
        },
        {
            "id": 3,
            "name": "Logitech Lift",
            "price": "249.99",
            "quantity": 150,
            "category_id": 3,
            "category": {"id": 3, "name": "Myszy"},
            "sku": "MYS_LOG_LIFT",
            "is_active": True,
        },
        {
            "id": 4,
            "name": "ASUS ROG Strix G16",
            "price": "4999.99",
            "quantity": 7,
            "category_id": 2,
            "category": {"id": 2, "name": "Laptopy"},
            "sku": "LAP_ASU_ROG_STRIX_G16",
            "is_active": True,
        },
    ]

    # Check if the seeded data is present
    response = api_client.get_products()
    assert response.ok

    actual_products = response.json()

    assert actual_products == expected_products
