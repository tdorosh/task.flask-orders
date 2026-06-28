from sqlalchemy import exists, select

from apps.auth.models import User
from extensions import db


def get_user_by_id(user_id: int) -> User | None:
    return db.session.get(User, user_id)


def get_user_by_email(email: str) -> User | None:
    stmt = select(User).where(User.email == email)
    return db.session.execute(stmt).scalar_one_or_none()


def user_exists_by_email(email: str) -> bool:
    stmt = select(exists().where(User.email == email))
    return db.session.execute(stmt).scalar_one()
