from functools import wraps

from extensions import db


def transactional(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            response = fn(*args, **kwargs)
            db.session.commit()
            return response
        except Exception:
            db.session.rollback()
            raise

    return wrapper
