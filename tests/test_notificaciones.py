from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _login(email_slug: str):
    email = f"notif-{email_slug}@example.com"
    client.post(
        "/api/v1/register",
        json={"email": email, "password": "testpass123", "nombre": email_slug, "rol": "admin"},
    )
    resp = client.post("/api/v1/login", json={"email": email, "password": "testpass123"})
    return resp.json()["access_token"]


def _login_user(email_slug: str, rol: str = "admin"):
    email = f"notif-{email_slug}@example.com"
    client.post(
        "/api/v1/register",
        json={"email": email, "password": "testpass123", "nombre": email_slug, "rol": rol},
    )
    resp = client.post("/api/v1/login", json={"email": email, "password": "testpass123"})
    return resp.json()["access_token"]


def test_list_notificaciones_empty():
    token = _login("list-empty")
    resp = client.get(
        "/api/v1/notificaciones",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 0
    assert data["items"] == []


def test_count_no_leidas():
    token = _login("count-nl")
    resp = client.get(
        "/api/v1/notificaciones/no-leidas",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert resp.json()["total"] == 0


def test_mark_not_found():
    token = _login("mark-nf")
    resp = client.put(
        "/api/v1/notificaciones/99999/leer",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 404


def test_mark_all_read_empty():
    token = _login("mark-all")
    resp = client.put(
        "/api/v1/notificaciones/leer-todas",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 204


def test_delete_not_found():
    token = _login("del-nf")
    resp = client.delete(
        "/api/v1/notificaciones/99999",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 404


def test_filter_by_tipo():
    token = _login("filtro")
    resp = client.get(
        "/api/v1/notificaciones?tipo=stock_bajo",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200


def test_non_admin_can_list():
    token = _login_user("vent-notif", rol="ventas")
    resp = client.get(
        "/api/v1/notificaciones",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200


def test_websocket_invalid_token():
    with client.websocket_connect("/api/v1/ws/notificaciones?token=invalid") as ws:
        data = ws.receive()
        assert data is None
