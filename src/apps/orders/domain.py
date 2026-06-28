from decimal import Decimal

from apps.orders.models import OrderStatus
from utils.domain import BaseDomain
from utils.exceptions import DomainError
from utils.pricing import calculate_total


class OrderItemDomain(BaseDomain):
    @property
    def total(self) -> Decimal:
        return self.instance.quantity * self.instance.price


class OrderDomain(BaseDomain):
    @property
    def total(self) -> Decimal:
        return calculate_total(
            prices=[item.price for item in self.instance.items],
            quantities=[item.quantity for item in self.instance.items],
        )

    @property
    def can_be_cancelled(self) -> bool:
        return self.instance.status == OrderStatus.NEW

    def cancel(self):
        if not self.can_be_cancelled:
            raise DomainError("Order cannot be cancelled")

        self.instance.status = OrderStatus.CANCELLED
