import pytest
from flask_jwt_extended import create_access_token, create_refresh_token

from .builders import make_user


@pytest.fixture
def api_client(app):
    return app.test_client()


@pytest.fixture
def staff_user(db):
    return make_user(is_staff=True)


@pytest.fixture
def regular_user(db):
    return make_user()


@pytest.fixture
def staff_token(app, staff_user):
    return create_access_token(identity=str(staff_user.id))


@pytest.fixture
def user_token(app, regular_user):
    return create_access_token(identity=str(regular_user.id))


@pytest.fixture
def refresh_token(app, regular_user):
    return create_refresh_token(identity=str(regular_user.id))
