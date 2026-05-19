from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _register_and_login_admin():
    client.post(
        "/api/v1/register",
        json={"email": "ad-test@example.com", "password": "testpass123", "nombre": "Ad Test", "rol": "admin"},
    )
    resp = client.post(
        "/api/v1/login",
        json={"email": "ad-test@example.com", "password": "testpass123"},
    )
    return resp.json()["access_token"]


def test_get_company_not_found():
    token = _register_and_login_admin()
    resp = client.get(
        "/api/v1/config/company",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 404


def test_upsert_company():
    token = _register_and_login_admin()
    resp = client.put(
        "/api/v1/config/company",
        json={
            "nombre": "Abacubiertas S.A.S.",
            "nit": "900123456-7",
            "direccion": "Calle 123 #45-67",
            "telefono": "3001234567",
            "email": "info@abacubiertas.com",
            "regimen": "comun",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["nombre"] == "Abacubiertas S.A.S."
    assert data["nit"] == "900123456-7"
    return data


def test_get_company():
    token = _register_and_login_admin()
    test_upsert_company()
    resp = client.get(
        "/api/v1/config/company",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["nombre"] == "Abacubiertas S.A.S."


def test_create_setting():
    token = _register_and_login_admin()
    resp = client.post(
        "/api/v1/config/settings",
        json={
            "seccion": "impuesto",
            "clave": "iva",
            "valor": "19.00",
            "descripcion": "Impuesto al Valor Agregado",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["clave"] == "iva"
    assert data["seccion"] == "impuesto"
    assert data["valor"] == "19.00"
    return data["id_config"]


def test_create_duplicate_setting_raises_conflict():
    token = _register_and_login_admin()
    test_create_setting()
    resp = client.post(
        "/api/v1/config/settings",
        json={
            "seccion": "impuesto",
            "clave": "iva",
            "valor": "19.00",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 409


def test_list_settings():
    token = _register_and_login_admin()
    test_create_setting()
    resp = client.get(
        "/api/v1/config/settings",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data
    assert data["total"] >= 1


def test_list_settings_by_section():
    token = _register_and_login_admin()
    test_create_setting()
    resp = client.get(
        "/api/v1/config/settings?seccion=impuesto",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert all(s["seccion"] == "impuesto" for s in data["items"])


def test_get_setting_by_id():
    token = _register_and_login_admin()
    setting_id = test_create_setting()
    resp = client.get(
        f"/api/v1/config/settings/{setting_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert resp.json()["id_config"] == setting_id


def test_update_setting():
    token = _register_and_login_admin()
    setting_id = test_create_setting()
    resp = client.put(
        f"/api/v1/config/settings/{setting_id}",
        json={"valor": "5.00", "descripcion": "IVA reducido"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["valor"] == "5.00"
    assert data["descripcion"] == "IVA reducido"


def test_delete_setting():
    token = _register_and_login_admin()
    setting_id = test_create_setting()
    resp = client.delete(
        f"/api/v1/config/settings/{setting_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 204
    get_resp = client.get(
        f"/api/v1/config/settings/{setting_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert get_resp.status_code == 404


def test_invalid_section_raises_error():
    token = _register_and_login_admin()
    resp = client.get(
        "/api/v1/config/settings?seccion=invalida",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422
