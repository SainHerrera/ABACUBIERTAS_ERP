from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _register_and_login():
    client.post(
        "/api/v1/register",
        json={"email": "cli-test@example.com", "password": "testpass123", "nombre": "Cli Test", "rol": "admin"},
    )
    resp = client.post(
        "/api/v1/login",
        json={"email": "cli-test@example.com", "password": "testpass123"},
    )
    return resp.json()["access_token"]


def _create_client(token, nombre="Cliente Test", nit="123456789", **kwargs):
    data = {
        "nombre_razon_social": nombre,
        "nit_cc": nit,
        "telefono": "3001234567",
        "email": "cliente@test.com",
        "direccion": "Calle 123",
        "ciudad": "Bogotá",
    }
    data.update(kwargs)
    resp = client.post(
        "/api/v1/clients",
        json=data,
        headers={"Authorization": f"Bearer {token}"},
    )
    return resp


def test_create_client():
    token = _register_and_login()
    resp = _create_client(token, "Cliente Test Uno", "111111111")
    assert resp.status_code == 201
    data = resp.json()
    assert data["nombre_razon_social"] == "Cliente Test Uno"
    assert data["nit_cc"] == "111111111"
    assert data["tipo_cliente"] == "persona_natural"
    assert data["estado"] == "activo"
    return data["id_cliente"]


def test_create_duplicate_nit_raises_conflict():
    token = _register_and_login()
    nit = "222222222"
    _create_client(token, "Cliente Duplicado", nit)
    resp = _create_client(token, "Cliente Duplicado 2", nit)
    assert resp.status_code == 409


def test_create_client_invalid_email():
    token = _register_and_login()
    resp = _create_client(token, "Cliente Email Invalido", "333333333", email="email-invalido")
    assert resp.status_code == 422


def test_list_clients_pagination():
    token = _register_and_login()
    _create_client(token, "Cliente Pag 1", "444444441")
    _create_client(token, "Cliente Pag 2", "444444442")
    resp = client.get(
        "/api/v1/clients?skip=0&limit=1",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data
    assert len(data["items"]) <= 1


def test_list_clients_search():
    token = _register_and_login()
    _create_client(token, "ClienteABuscar", "555555555")
    resp = client.get(
        "/api/v1/clients?search=ABuscar",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1
    assert "ClienteABuscar" in [c["nombre_razon_social"] for c in data["items"]]


def test_get_client_by_id():
    token = _register_and_login()
    create_resp = _create_client(token, "Cliente GetById", "666666666")
    client_id = create_resp.json()["id_cliente"]
    resp = client.get(
        f"/api/v1/clients/{client_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["id_cliente"] == client_id
    assert data["nombre_razon_social"] == "Cliente GetById"


def test_get_client_not_found():
    token = _register_and_login()
    resp = client.get(
        "/api/v1/clients/99999",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 404


def test_update_client():
    token = _register_and_login()
    create_resp = _create_client(token, "Cliente Update", "777777777")
    client_id = create_resp.json()["id_cliente"]
    resp = client.put(
        f"/api/v1/clients/{client_id}",
        json={"telefono": "3119998888", "ciudad": "Medellín"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["telefono"] == "3119998888"
    assert data["ciudad"] == "Medellín"


def test_delete_client_soft_delete():
    token = _register_and_login()
    create_resp = _create_client(token, "Cliente Delete", "888888888")
    client_id = create_resp.json()["id_cliente"]
    resp = client.delete(
        f"/api/v1/clients/{client_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 204
    get_resp = client.get(
        f"/api/v1/clients/{client_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert get_resp.status_code == 404


def test_filter_clients_by_estado():
    token = _register_and_login()
    _create_client(token, "Cliente Filtro Estado", "999999991")
    resp = client.get(
        "/api/v1/clients?estado=activo",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert all(c["estado"] == "activo" for c in data["items"])


def test_filter_clients_by_tipo():
    token = _register_and_login()
    _create_client(token, "Cliente Tipo Empresa", "999999992", tipo_cliente="empresa")
    resp = client.get(
        "/api/v1/clients?tipo=empresa",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1
    assert any(c["tipo_cliente"] == "empresa" for c in data["items"])
