from functools import wraps

from flask import g
from flask_jwt_extended import get_jwt_identity

from repositories import user_repo
from utils.exceptions import ForbiddenError


def get_current_user_id() -> int:
    return int(get_jwt_identity())


def staff_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = user_repo.get_user_by_id(get_current_user_id())

        if not user or not (user.is_staff or user.is_admin):
            raise ForbiddenError("Staff access required")

        g.current_user = user

        return fn(*args, **kwargs)

    return wrapper
