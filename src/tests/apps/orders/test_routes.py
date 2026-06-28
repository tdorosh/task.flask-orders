from decimal import Decimal

from apps.orders.models import Order, OrderStatus
from extensions import db
from tests.builders import make_client, make_order, make_order_item, make_product


def test_calculate_order(api_client, user_token):
    product = make_product(price=Decimal("10.00"))

    response = api_client.post(
        "/api/v1/orders/calculate",
        json={"items": [{"product_id": product.id, "quantity": 3}]},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 200
    assert response.json["total"] == "30.00"


def test_calculate_order_unauthorized(api_client):
    response = api_client.post(
        "/api/v1/orders/calculate",
        json={"items": [{"product_id": 1, "quantity": 1}]},
    )

    assert response.status_code == 401


def test_create_order(api_client, user_token, regular_user):
    client = make_client(user_id=regular_user.id)
    product = make_product(price=Decimal("10.00"), stock=10, reserved_stock=0)

    response = api_client.post(
        "/api/v1/orders/",
        json={"items": [{"product_id": product.id, "quantity": 2}]},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 201

    data = response.json
    assert data["client_id"] == client.id
    assert data["status"] == OrderStatus.NEW.value
    assert data["total"] == "20.00"
    assert len(data["items"]) == 1
    assert data["items"][0]["product_id"] == product.id
    assert data["items"][0]["quantity"] == 2
    assert data["items"][0]["price"] == "10.00"
    assert product.reserved_stock == 2

    created_order = db.session.get(Order, data["id"])

    assert created_order is not None
    assert created_order.client_id == client.id
    assert created_order.status == OrderStatus.NEW
    assert len(created_order.items) == 1

    created_item = created_order.items[0]

    assert created_item.product_id == product.id
    assert created_item.quantity == 2
    assert created_item.price == Decimal("10.00")


def test_create_order_requires_client_profile(api_client, user_token):
    product = make_product(stock=10)

    response = api_client.post(
        "/api/v1/orders/",
        json={"items": [{"product_id": product.id, "quantity": 1}]},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 403


def test_create_order_invalid_payload(api_client, user_token, regular_user):
    make_client(user_id=regular_user.id)

    response = api_client.post(
        "/api/v1/orders/",
        json={"items": []},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 400


def test_cancel_order(api_client, user_token, regular_user):
    client = make_client(user_id=regular_user.id)
    product = make_product(stock=10, reserved_stock=2)
    order = make_order(client_id=client.id)
    make_order_item(order=order, product=product, quantity=2)

    response = api_client.post(
        f"/api/v1/orders/{order.id}/cancel",
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 200
    assert response.json["status"] == OrderStatus.CANCELLED.value
    assert product.reserved_stock == 0


def test_cancel_order_not_found(api_client, user_token, regular_user):
    make_client(user_id=regular_user.id)

    response = api_client.post(
        "/api/v1/orders/999/cancel",
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 404


def test_get_my_orders(api_client, user_token, regular_user):
    client = make_client(user_id=regular_user.id)
    product = make_product()
    order = make_order(client_id=client.id)
    make_order_item(order=order, product=product)

    response = api_client.get(
        "/api/v1/orders/my",
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 200
    assert len(response.json["items"]) == 1
    assert response.json["items"][0]["id"] == order.id


def test_staff_get_client_orders(api_client, staff_token, regular_user):
    client = make_client(user_id=regular_user.id)
    product = make_product()
    order = make_order(client_id=client.id)
    make_order_item(order=order, product=product)

    response = api_client.get(
        f"/api/v1/orders/client/{client.id}",
        headers={"Authorization": f"Bearer {staff_token}"},
    )

    assert response.status_code == 200
    assert len(response.json["items"]) == 1
    assert response.json["items"][0]["id"] == order.id


def test_regular_user_cannot_get_client_orders(api_client, user_token, regular_user):
    client = make_client(user_id=regular_user.id)

    response = api_client.get(
        f"/api/v1/orders/client/{client.id}",
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 403
