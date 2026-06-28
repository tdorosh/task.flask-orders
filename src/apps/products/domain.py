from utils.domain import BaseDomain
from utils.exceptions import DomainError


class ProductDomain(BaseDomain):
    @property
    def available_stock(self) -> int:
        return self.instance.stock - self.instance.reserved_stock

    def _validate_quantity(self, quantity: int):
        if quantity <= 0:
            raise DomainError("Quantity must be positive")

    def reserve(self, quantity: int):
        self._validate_quantity(quantity)

        if self.available_stock < quantity:
            raise DomainError("Not enough available stock")

        self.instance.reserved_stock += quantity

    def release(self, quantity: int):
        self._validate_quantity(quantity)

        if self.instance.reserved_stock < quantity:
            raise DomainError("Not enough reserved stock")

        self.instance.reserved_stock -= quantity
