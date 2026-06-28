from decimal import Decimal

import pytest

from apps.orders.dto import OrderItemDTO
from apps.orders.models import OrderStatus
from apps.orders.services import order_service
from tests.builders import (
    make_client,
    make_order,
    make_order_item,
    make_product,
    make_user,
)
from utils.exceptions import DomainError, NotFoundError


def test_calculate_order_total(db):
    product_1 = make_product(price=Decimal("10.00"))
    product_2 = make_product(price=Decimal("2.50"))

    total = order_service.calculate(
        [
            OrderItemDTO(product_id=product_1.id, quantity=2),
            OrderItemDTO(product_id=product_2.id, quantity=4),
        ]
    )

    assert total == Decimal("30.00")


def test_calculate_rejects_empty_items(db):
    with pytest.raises(DomainError):
        order_service.calculate([])


def test_calculate_rejects_invalid_quantity(db):
    with pytest.raises(DomainError):
        order_service.calculate([OrderItemDTO(product_id=1, quantity=0)])


def test_calculate_raises_not_found_for_missing_product(db):
    with pytest.raises(NotFoundError):
        order_service.calculate([OrderItemDTO(product_id=999, quantity=1)])


def test_place_order_reserves_stock(db):
    user = make_user()
    client = make_client(user_id=user.id)
    product = make_product(stock=10, reserved_stock=0, price=Decimal("100.00"))

    order = order_service.place(
        client_id=client.id,
        items=[OrderItemDTO(product_id=product.id, quantity=3)],
    )

    assert order.id is not None
    assert len(order.items) == 1
    assert order.items[0].price == Decimal("100.00")
    assert product.reserved_stock == 3


def test_place_order_not_enough_stock(db):
    user = make_user()
    client = make_client(user_id=user.id)
    product = make_product(stock=2, reserved_stock=0)

    with pytest.raises(DomainError):
        order_service.place(
            client_id=client.id,
            items=[OrderItemDTO(product_id=product.id, quantity=3)],
        )


def test_place_rejects_empty_items(db, regular_user):
    client = make_client(user_id=regular_user.id)

    with pytest.raises(DomainError):
        order_service.place(client_id=client.id, items=[])


def test_place_rejects_invalid_quantity(db, regular_user):
    client = make_client(user_id=regular_user.id)

    with pytest.raises(DomainError):
        order_service.place(
            client_id=client.id,
            items=[OrderItemDTO(product_id=1, quantity=0)],
        )


def test_place_raises_not_found_for_missing_product(db, regular_user):
    client = make_client(user_id=regular_user.id)

    with pytest.raises(NotFoundError):
        order_service.place(
            client_id=client.id,
            items=[OrderItemDTO(product_id=999, quantity=1)],
        )


def test_cancel_order_releases_stock(db):
    user = make_user()
    client = make_client(user_id=user.id)
    product = make_product(stock=10, reserved_stock=3)
    order = make_order(client_id=client.id)
    make_order_item(order=order, product=product, quantity=3)

    cancelled = order_service.cancel(order_id=order.id, client_id=client.id)

    assert cancelled.status == OrderStatus.CANCELLED
    assert product.reserved_stock == 0


def test_cancel_order_not_found(db):
    with pytest.raises(NotFoundError):
        order_service.cancel(order_id=999, client_id=999)
