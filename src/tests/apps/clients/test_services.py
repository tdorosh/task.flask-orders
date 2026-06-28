import pytest

from apps.clients.dto import CreateClientDTO
from apps.clients.services import create_client_service
from tests.builders import make_client, make_user
from utils.exceptions import ConflictError


def test_create_client(db):
    user = make_user()

    dto = CreateClientDTO(
        user_id=user.id,
        name="Test Client",
        phone="123456789",
    )

    client = create_client_service(dto)
    db.session.flush()

    assert client.id is not None
    assert client.user_id == user.id
    assert client.name == "Test Client"
    assert client.phone == "123456789"


def test_create_client_duplicate(db):
    user = make_user()

    make_client(user_id=user.id)

    dto = CreateClientDTO(
        user_id=user.id,
        name="Test Client",
    )

    with pytest.raises(ConflictError):
        create_client_service(dto)
