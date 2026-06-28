from flask_sqlalchemy.query import Query
from sqlalchemy import select

from apps.orders.models import Order
from extensions import db


def get_order_for_update(*, order_id: int, client_id: int) -> Order | None:
    """
    Returns order locked for update within current DB transaction.
    Intended for state-changing operations only.
    """
    stmt = (
        select(Order)
        .where(Order.id == order_id, Order.client_id == client_id)
        .with_for_update()
    )

    return db.session.execute(stmt).scalar_one_or_none()


def get_client_orders_query(client_id: int) -> Query:
    return Order.query.filter_by(client_id=client_id)
