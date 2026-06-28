def test_register(api_client):
    response = api_client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@test.com",
            "password": "password123",
        },
    )

    assert response.status_code == 201

    data = response.json
    assert data["email"] == "test@test.com"
    assert "id" in data


def test_register_duplicate(api_client):
    api_client.post(
        "/api/v1/auth/register",
        json={"email": "test@test.com", "password": "password123"},
    )

    response = api_client.post(
        "/api/v1/auth/register",
        json={"email": "test@test.com", "password": "password123"},
    )

    assert response.status_code == 409


def test_register_invalid_payload(api_client):
    response = api_client.post(
        "/api/v1/auth/register",
        json={"email": "invalid", "password": "123"},
    )

    assert response.status_code == 400


def test_login(api_client):
    api_client.post(
        "/api/v1/auth/register",
        json={"email": "test@test.com", "password": "password123"},
    )

    response = api_client.post(
        "/api/v1/auth/login",
        json={"email": "test@test.com", "password": "password123"},
    )

    assert response.status_code == 200

    data = response.json
    assert "access_token" in data
    assert "refresh_token" in data


def test_login_invalid_payload(api_client):
    response = api_client.post(
        "/api/v1/auth/login",
        json={"email": "invalid", "password": ""},
    )

    assert response.status_code == 400


def test_login_invalid(api_client):
    response = api_client.post(
        "/api/v1/auth/login",
        json={"email": "no@exists.com", "password": "123"},
    )

    assert response.status_code == 401


def test_refresh(api_client, refresh_token):
    response = api_client.post(
        "/api/v1/auth/refresh",
        headers={"Authorization": f"Bearer {refresh_token}"},
    )

    assert response.status_code == 200
    assert "access_token" in response.json
