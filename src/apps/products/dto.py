from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class CreateProductDTO:
    title: str
    price: Decimal
    stock: int
