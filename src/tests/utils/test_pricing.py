from decimal import Decimal

import pytest

from utils.pricing import calculate_total


def test_calculate_total():
    total = calculate_total(
        prices=[Decimal("10.00"), Decimal("2.50")],
        quantities=[2, 4],
    )

    assert total == Decimal("30.00")


def test_calculate_total_empty_lists():
    assert calculate_total(prices=[], quantities=[]) == 0


def test_calculate_total_requires_same_lengths():
    with pytest.raises(ValueError):
        calculate_total(
            prices=[Decimal("10.00")],
            quantities=[1, 2],
        )
