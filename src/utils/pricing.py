from decimal import Decimal


def calculate_total(prices: list[Decimal], quantities: list[int]) -> Decimal:
    return sum(
        (p * q for p, q in zip(prices, quantities, strict=True)),
        Decimal("0"),
    )
