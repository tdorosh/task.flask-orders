from sqlalchemy import select
from sqlalchemy.engine import Row

from apps.products.models import Product
from extensions import db


def get_products_for_update(product_ids: list[int]) -> list[Product]:
    """
    Fetch products with row-level locks for update.
    Ordered by id to prevent deadlocks when multiple transactions
    lock overlapping sets of products.
    """
    stmt = (
        select(Product)
        .where(Product.id.in_(product_ids))
        .order_by(Product.id)
        .with_for_update()
    )

    return db.session.execute(stmt).scalars().all()


def get_product_prices(product_ids: list[int]) -> list[Row]:
    """
    Fetch product id and price pairs for the given ids.
    Used for order total calculation without loading full product objects.
    """
    stmt = select(Product.id, Product.price).where(Product.id.in_(product_ids))

    return db.session.execute(stmt).all()
