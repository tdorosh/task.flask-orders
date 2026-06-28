from functools import wraps

from flask import g

from apps.auth.utils import get_current_user_id
from repositories import client_repo
from utils.exceptions import ForbiddenError


def client_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        client = client_repo.get_client_by_user_id(get_current_user_id())

        if not client:
            raise ForbiddenError("Client profile required")

        g.client = client

        return fn(*args, **kwargs)

    return wrapper
