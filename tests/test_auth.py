from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_register_user():
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "test@example.com", "password": "testpass123", "nombre": "Test User", "rol": "ventas"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["nombre"] == "Test User"
    assert data["rol"] == "ventas"


def test_login():
    client.post(
        "/api/v1/auth/register",
        json={"email": "login@example.com", "password": "testpass123", "nombre": "Login User", "rol": "admin"},
    )
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "login@example.com", "password": "testpass123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_credentials():
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "nonexistent@example.com", "password": "wrongpass"},
    )
    assert response.status_code == 401


def test_protected_endpoint_requires_auth():
    response = client.get("/api/v1/auth/users")
    assert response.status_code == 403
