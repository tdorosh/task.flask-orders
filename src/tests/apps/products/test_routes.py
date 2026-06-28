from apps.products.models import Product


def test_create_product(api_client, staff_token):
    response = api_client.post(
        "/api/v1/products/",
        json={
            "title": "Phone",
            "price": "100.00",
            "stock": 10,
        },
        headers={"Authorization": f"Bearer {staff_token}"},
    )

    assert response.status_code == 201

    data = response.json

    assert "id" in data
    assert data["title"] == "Phone"
    assert data["price"] == "100.00"
    assert data["stock"] == 10
    assert data["reserved_stock"] == 0

    created_product = Product.query.filter_by(id=data["id"]).first()

    assert created_product is not None
    assert created_product.title == "Phone"
    assert str(created_product.price) == "100.00"
    assert created_product.stock == 10
    assert created_product.reserved_stock == 0


def test_create_product_unauthorized(api_client):
    response = api_client.post(
        "/api/v1/products/",
        json={"title": "Phone", "price": "100", "stock": 10},
    )

    assert response.status_code == 401


def test_create_product_forbidden(api_client, user_token):
    response = api_client.post(
        "/api/v1/products/",
        json={"title": "Phone", "price": "100", "stock": 10},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 403


def test_create_product_invalid_payload(api_client, staff_token):
    response = api_client.post(
        "/api/v1/products/",
        json={"price": "100", "stock": 10},  # no title
        headers={"Authorization": f"Bearer {staff_token}"},
    )

    assert response.status_code == 400


def test_create_product_with_negative_stock(api_client, staff_token):
    response = api_client.post(
        "/api/v1/products/",
        json={"title": "Phone", "price": "100.00", "stock": -1},
        headers={"Authorization": f"Bearer {staff_token}"},
    )

    assert response.status_code == 400


def test_create_product_with_zero_price(api_client, staff_token):
    response = api_client.post(
        "/api/v1/products/",
        json={"title": "Phone", "price": "0.00", "stock": 10},
        headers={"Authorization": f"Bearer {staff_token}"},
    )

    assert response.status_code == 400
