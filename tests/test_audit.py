from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _register_and_login_admin():
    client.post(
        "/api/v1/register",
        json={"email": "aud-admin@example.com", "password": "testpass123", "nombre": "Aud Admin", "rol": "admin"},
    )
    resp = client.post(
        "/api/v1/login",
        json={"email": "aud-admin@example.com", "password": "testpass123"},
    )
    return resp.json()["access_token"]


def _register_and_login(user_slug: str, rol: str = "admin"):
    email = f"aud-{user_slug}@example.com"
    client.post(
        "/api/v1/register",
        json={"email": email, "password": "testpass123", "nombre": user_slug, "rol": rol},
    )
    resp = client.post(
        "/api/v1/login",
        json={"email": email, "password": "testpass123"},
    )
    return resp.json()["access_token"]


def test_list_audit_logs_empty():
    token = _register_and_login_admin()
    resp = client.get(
        "/api/v1/audit/logs",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 0
    assert data["items"] == []


def test_list_audit_logs_with_filter():
    token = _register_and_login_admin()
    resp = client.get(
        "/api/v1/audit/logs?entidad=producto",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200


def test_get_audit_log_not_found():
    token = _register_and_login_admin()
    resp = client.get(
        "/api/v1/audit/logs/99999",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 404


def test_get_entity_audit_logs_empty():
    token = _register_and_login_admin()
    resp = client.get(
        "/api/v1/audit/logs/entity/producto/1",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert resp.json() == []


def test_invalid_entity_raises_error():
    token = _register_and_login_admin()
    resp = client.get(
        "/api/v1/audit/logs?entidad=invalida",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422


def test_invalid_action_raises_error():
    token = _register_and_login_admin()
    resp = client.get(
        "/api/v1/audit/logs?accion=invalid_action",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422


def test_invalid_entity_in_entity_endpoint_raises_error():
    token = _register_and_login_admin()
    resp = client.get(
        "/api/v1/audit/logs/entity/invalida/1",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422


def test_non_admin_cannot_access():
    token = _register_and_login("vendedor", rol="ventas")
    resp = client.get(
        "/api/v1/audit/logs",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 403
