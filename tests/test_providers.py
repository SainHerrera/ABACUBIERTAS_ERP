from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _register_and_login():
    client.post(
        "/api/v1/register",
        json={"email": "prov-test@example.com", "password": "testpass123", "nombre": "Prov Test", "rol": "admin"},
    )
    resp = client.post(
        "/api/v1/login",
        json={"email": "prov-test@example.com", "password": "testpass123"},
    )
    return resp.json()["access_token"]


def _create_provider(token, nombre="Proveedor Test", nit="800123456", **kwargs):
    data = {
        "nombre_empresa": nombre,
        "nit": nit,
        "contacto": "Contacto Test",
        "telefono": "3151234567",
        "email": "proveedor@test.com",
        "direccion": "Calle 50 #20-30",
        "ciudad": "Bogotá",
        "categoria_material": "general",
    }
    data.update(kwargs)
    resp = client.post(
        "/api/v1/providers",
        json=data,
        headers={"Authorization": f"Bearer {token}"},
    )
    return resp


def test_create_provider():
    token = _register_and_login()
    resp = _create_provider(token, "Proveedor Test Uno", "111111111")
    assert resp.status_code == 201
    data = resp.json()
    assert data["nombre_empresa"] == "Proveedor Test Uno"
    assert data["nit"] == "111111111"
    assert data["categoria_material"] == "general"
    assert data["estado"] == "activo"
    return data["id_proveedor"]


def test_create_duplicate_nit_raises_conflict():
    token = _register_and_login()
    nit = "222222222"
    _create_provider(token, "Prov Duplicado", nit)
    resp = _create_provider(token, "Prov Duplicado 2", nit)
    assert resp.status_code == 409


def test_create_provider_invalid_email():
    token = _register_and_login()
    resp = _create_provider(token, "Prov Email Inválido", "333333333", email="email-invalido")
    assert resp.status_code == 422


def test_list_providers_pagination():
    token = _register_and_login()
    _create_provider(token, "Prov Pag 1", "444444441")
    _create_provider(token, "Prov Pag 2", "444444442")
    resp = client.get(
        "/api/v1/providers?skip=0&limit=1",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data
    assert len(data["items"]) <= 1


def test_list_providers_search():
    token = _register_and_login()
    _create_provider(token, "ProveedorABuscar", "555555555")
    resp = client.get(
        "/api/v1/providers?search=ABuscar",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1
    assert "ProveedorABuscar" in [p["nombre_empresa"] for p in data["items"]]


def test_get_provider_by_id():
    token = _register_and_login()
    create_resp = _create_provider(token, "Prov GetById", "666666666")
    provider_id = create_resp.json()["id_proveedor"]
    resp = client.get(
        f"/api/v1/providers/{provider_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["id_proveedor"] == provider_id
    assert data["nombre_empresa"] == "Prov GetById"


def test_get_provider_not_found():
    token = _register_and_login()
    resp = client.get(
        "/api/v1/providers/99999",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 404


def test_update_provider():
    token = _register_and_login()
    create_resp = _create_provider(token, "Prov Update", "777777777")
    provider_id = create_resp.json()["id_proveedor"]
    resp = client.put(
        f"/api/v1/providers/{provider_id}",
        json={"telefono": "3168889999", "ciudad": "Medellín", "estado": "preferente"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["telefono"] == "3168889999"
    assert data["ciudad"] == "Medellín"
    assert data["estado"] == "preferente"


def test_delete_provider_soft_delete():
    token = _register_and_login()
    create_resp = _create_provider(token, "Prov Delete", "888888888")
    provider_id = create_resp.json()["id_proveedor"]
    resp = client.delete(
        f"/api/v1/providers/{provider_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 204
    get_resp = client.get(
        f"/api/v1/providers/{provider_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert get_resp.status_code == 404


def test_filter_providers_by_estado():
    token = _register_and_login()
    _create_provider(token, "Prov Filtro Estado", "999999991")
    resp = client.get(
        "/api/v1/providers?estado=activo",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert all(p["estado"] == "activo" for p in data["items"])


def test_filter_providers_by_categoria():
    token = _register_and_login()
    _create_provider(token, "Prov Categoria", "999999992", categoria_material="materia_prima")
    resp = client.get(
        "/api/v1/providers?categoria=materia_prima",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1
    assert any(p["categoria_material"] == "materia_prima" for p in data["items"])
