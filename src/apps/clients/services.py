from extensions import db
from repositories import client_repo
from utils.exceptions import ConflictError

from .dto import CreateClientDTO
from .models import Client


def create_client_service(dto: CreateClientDTO) -> Client:
    if client_repo.client_exists_by_user_id(dto.user_id):
        raise ConflictError("Client already exists for this user")

    client = Client(user_id=dto.user_id, name=dto.name, phone=dto.phone)
    db.session.add(client)
    db.session.flush()
    return client
