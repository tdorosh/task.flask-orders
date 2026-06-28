from dataclasses import dataclass


@dataclass(frozen=True)
class OrderItemDTO:
    product_id: int
    quantity: int
