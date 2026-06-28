from decimal import Decimal

import pytest

from apps.orders.domain import OrderDomain, OrderItemDomain
from apps.orders.models import Order, OrderItem, OrderStatus
from utils.exceptions import DomainError


def test_order_item_total():
    item = OrderItem(quantity=3, price=Decimal("10.00"))
    assert OrderItemDomain(item).total == Decimal("30.00")


def test_order_total():
    order = Order(
        items=[
            OrderItem(quantity=2, price=Decimal("10.00")),
            OrderItem(quantity=1, price=Decimal("5.50")),
        ]
    )

    assert OrderDomain(order).total == Decimal("25.50")


def test_new_order_can_be_cancelled():
    order = Order(status=OrderStatus.NEW)
    assert OrderDomain(order).can_be_cancelled is True


@pytest.mark.parametrize(
    "status",
    [
        OrderStatus.PAID,
        OrderStatus.SHIPPED,
        OrderStatus.DONE,
        OrderStatus.CANCELLED,
    ],
)
def test_non_new_order_cannot_be_cancelled(status):
    order = Order(status=status)
    assert OrderDomain(order).can_be_cancelled is False


def test_cancel_new_order():
    order = Order(status=OrderStatus.NEW)
    OrderDomain(order).cancel()
    assert order.status == OrderStatus.CANCELLED


def test_cancel_non_new_order():
    order = Order(status=OrderStatus.PAID)

    with pytest.raises(DomainError):
        OrderDomain(order).cancel()
