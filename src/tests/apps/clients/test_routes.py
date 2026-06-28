from apps.clients.models import Client
from tests.builders import make_client


def test_create_client_by_staff(api_client, staff_token, regular_user):
    response = api_client.post(
        "/api/v1/clients/",
        json={
            "user_id": regular_user.id,
            "name": "Test Client",
            "phone": "+38099123456",
        },
        headers={"Authorization": f"Bearer {staff_token}"},
    )

    assert response.status_code == 201

    data = response.json

    assert "id" in data
    assert data["user_id"] == regular_user.id
    assert data["name"] == "Test Client"
    assert data["phone"] == "+38099123456"

    created_client = Client.query.filter_by(user_id=regular_user.id).first()

    assert created_client is not None
    assert created_client.user == regular_user
    assert created_client.name == "Test Client"
    assert created_client.phone == "+38099123456"


def test_create_client_by_staff_unauthorized(api_client):
    response = api_client.post(
        "/api/v1/clients/",
        json={"user_id": 1, "name": "Test Client"},
    )
    assert response.status_code == 401


def test_create_client_by_staff_forbidden(api_client, user_token, regular_user):
    response = api_client.post(
        "/api/v1/clients/",
        json={"user_id": regular_user.id, "name": "Test Client"},
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert response.status_code == 403


def test_create_client_by_staff_duplicate(api_client, staff_token, regular_user):
    make_client(user_id=regular_user.id)

    response = api_client.post(
        "/api/v1/clients/",
        json={"user_id": regular_user.id, "name": "Test Client"},
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    assert response.status_code == 409


def test_become_client(api_client, user_token, regular_user):
    response = api_client.post(
        "/api/v1/clients/become",
        json={"name": "Test Client", "phone": "+38099123456"},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 201

    data = response.json

    assert "id" in data
    assert data["name"] == "Test Client"
    assert data["phone"] == "+38099123456"
    assert data["user_id"] == regular_user.id

    created_client = Client.query.filter_by(user_id=regular_user.id).first()

    assert created_client is not None
    assert created_client.user == regular_user
    assert created_client.name == "Test Client"
    assert created_client.phone == "+38099123456"


def test_become_client_unauthorized(api_client):
    response = api_client.post(
        "/api/v1/clients/become",
        json={"name": "Test Client"},
    )
    assert response.status_code == 401


def test_become_api_client_duplicate(api_client, user_token, regular_user):
    make_client(user_id=regular_user.id)

    response = api_client.post(
        "/api/v1/clients/become",
        json={"name": "Test Client"},
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert response.status_code == 409
