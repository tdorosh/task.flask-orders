from sqlalchemy import exists, select

from apps.clients.models import Client
from extensions import db


def client_exists_by_user_id(user_id: int) -> bool:
    stmt = select(exists().where(Client.user_id == user_id))
    return db.session.execute(stmt).scalar_one()


def get_client_by_user_id(user_id: int) -> Client | None:
    stmt = select(Client).where(Client.user_id == user_id)
    return db.session.execute(stmt).scalar_one_or_none()
