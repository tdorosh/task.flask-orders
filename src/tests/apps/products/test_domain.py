import pytest

from apps.products.domain import ProductDomain
from apps.products.models import Product
from utils.exceptions import DomainError


def test_available_stock():
    product = Product(stock=10, reserved_stock=3)
    domain = ProductDomain(product)

    assert domain.available_stock == 7


def test_reserve_stock():
    product = Product(stock=10, reserved_stock=0)
    domain = ProductDomain(product)

    domain.reserve(3)

    assert product.reserved_stock == 3


def test_reserve_stock_with_already_reserved_stock():
    product = Product(stock=10, reserved_stock=8)
    domain = ProductDomain(product)

    domain.reserve(2)

    assert product.reserved_stock == 10


def test_reserve_stock_not_enough():
    product = Product(stock=5, reserved_stock=0)
    domain = ProductDomain(product)

    with pytest.raises(DomainError):
        domain.reserve(10)


def test_release_stock():
    product = Product(stock=10, reserved_stock=5)
    domain = ProductDomain(product)

    domain.release(2)

    assert product.reserved_stock == 3


def test_release_stock_not_enough_reserved():
    product = Product(stock=10, reserved_stock=1)
    domain = ProductDomain(product)

    with pytest.raises(DomainError):
        domain.release(2)


def test_invalid_quantity():
    product = Product(stock=10, reserved_stock=0)
    domain = ProductDomain(product)

    with pytest.raises(DomainError):
        domain.reserve(0)


def test_negative_quantity():
    product = Product(stock=10, reserved_stock=0)
    domain = ProductDomain(product)

    with pytest.raises(DomainError):
        domain.reserve(-1)
