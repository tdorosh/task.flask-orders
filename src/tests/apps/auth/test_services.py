import pytest

from apps.auth.models import User
from apps.auth.services import (
    authenticate_user_service,
    create_user,
    register_user_service,
)
from utils.exceptions import ConflictError, UnauthorizedError


def test_create_user(db):
    user = create_user(
        email="test@test.com",
        password="password123",
    )

    assert user.id is not None
    assert user.email == "test@test.com"
    assert user.password_hash != "password123"

    db_user = User.query.filter_by(email="test@test.com").first()
    assert db_user is not None


def test_create_user_duplicate(db):
    create_user(email="test@test.com", password="password123")

    with pytest.raises(ConflictError):
        create_user(email="test@test.com", password="password123")


def test_register_user(db):
    user = register_user_service(
        email="test@test.com",
        password="password123",
    )

    assert user.id is not None
    assert user.email == "test@test.com"
    assert user.password_hash is not None

    db_user = User.query.filter_by(email="test@test.com").first()
    assert db_user is not None
    assert db_user.email == "test@test.com"


def test_register_user_duplicate(db):
    register_user_service(
        email="test@test.com",
        password="password123",
    )

    with pytest.raises(ConflictError):
        register_user_service(
            email="test@test.com",
            password="password123",
        )


def test_authenticate_user_success(db):
    create_user(email="test@test.com", password="password123")

    user = authenticate_user_service(
        email="test@test.com",
        password="password123",
    )

    assert user.email == "test@test.com"


def test_authenticate_user_wrong_password(db):
    create_user(email="test@test.com", password="password123")

    with pytest.raises(UnauthorizedError):
        authenticate_user_service(
            email="test@test.com",
            password="wrong",
        )


def test_authenticate_user_not_found(db):
    with pytest.raises(UnauthorizedError):
        authenticate_user_service(
            email="no@exists.com",
            password="password123",
        )


def test_authenticate_user_normalizes_email(db):
    create_user(email="Test@Test.com", password="password123")

    user = authenticate_user_service(
        email="test@test.com",
        password="password123",
    )

    assert user.email == "test@test.com"
