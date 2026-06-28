from apps.auth.models import User
from extensions import db
from repositories import user_repo
from utils.email import normalize_email
from utils.exceptions import ConflictError, UnauthorizedError
from utils.security import hash_password, verify_password


def create_user(email: str, password: str, **flags) -> User:
    email = normalize_email(email)

    if user_repo.user_exists_by_email(email):
        raise ConflictError("Email already exists")

    user = User(
        email=email,
        password_hash=hash_password(password),
        **flags,
    )

    db.session.add(user)
    db.session.flush()

    return user


def register_user_service(email: str, password: str) -> User:
    return create_user(email=email, password=password)


def authenticate_user_service(email: str, password: str) -> User:
    email = normalize_email(email)
    user = user_repo.get_user_by_email(email)

    if not user or not verify_password(user.password_hash, password):
        raise UnauthorizedError("Invalid credentials")

    return user
