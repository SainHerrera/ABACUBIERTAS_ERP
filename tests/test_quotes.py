from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _register_and_login():
    client.post(
        "/api/v1/register",
        json={"email": "qt-test@example.com", "password": "testpass123", "nombre": "Qt Test", "rol": "admin"},
    )
    resp = client.post(
        "/api/v1/login",
        json={"email": "qt-test@example.com", "password": "testpass123"},
    )
    return resp.json()["access_token"]


def _create_client(token, nombre="Qt Cliente", nit="901234567"):
    resp = client.post(
        "/api/v1/clients",
        json={
            "nombre_razon_social": nombre,
            "nit_cc": nit,
            "telefono": "3001234567",
            "email": "cliente@test.com",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    return resp.json()["id_cliente"]


def _create_quote(token, client_id, **kwargs):
    data = {
        "id_cliente": client_id,
        "detalles": [
            {
                "id_producto": 1,
                "descripcion": "Producto de prueba",
                "cantidad": 2,
                "precio_unitario": 100.00,
                "descuento": 0,
            }
        ],
    }
    data.update(kwargs)
    resp = client.post(
        "/api/v1/quotes",
        json=data,
        headers={"Authorization": f"Bearer {token}"},
    )
    return resp


def test_create_quote():
    token = _register_and_login()
    client_id = _create_client(token, "COT Cliente 1", "901111111")
    resp = _create_quote(token, client_id)
    assert resp.status_code == 201
    data = resp.json()
    assert data["id_cliente"] == client_id
    assert data["estado"] == "borrador"
    assert data["numero_consecutivo"] is not None
    assert float(data["subtotal"]) == 200.00
    assert len(data["detalles"]) == 1
    return data["id_cotizacion"]


def test_create_quote_with_discount():
    token = _register_and_login()
    client_id = _create_client(token, "COT Cliente Desc", "902222222")
    data = {
        "id_cliente": client_id,
        "descuento": 10.00,
        "detalles": [
            {
                "id_producto": 1,
                "descripcion": "Producto con descuento",
                "cantidad": 1,
                "precio_unitario": 1000.00,
                "descuento": 0,
            }
        ],
    }
    resp = client.post(
        "/api/v1/quotes",
        json=data,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    # subtotal = 1000, descuento global 10% = 100, base = 900, iva 19% = 171, total = 1071
    assert float(data["subtotal"]) == 1000.00
    assert float(data["descuento"]) == 10.00
    assert float(data["impuestos"]) == 171.00
    assert float(data["total"]) == 1071.00


def test_list_quotes():
    token = _register_and_login()
    client_id = _create_client(token, "COT Cliente List", "903333333")
    _create_quote(token, client_id)
    _create_quote(token, client_id)
    resp = client.get(
        "/api/v1/quotes",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data
    assert len(data["items"]) >= 2


def test_get_quote_by_id():
    token = _register_and_login()
    client_id = _create_client(token, "COT Cliente Get", "904444444")
    quote_id = test_create_quote()
    resp = client.get(
        f"/api/v1/quotes/{quote_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["id_cotizacion"] == quote_id
    assert len(data["detalles"]) >= 1


def test_get_quote_not_found():
    token = _register_and_login()
    resp = client.get(
        "/api/v1/quotes/99999",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 404


def test_update_quote():
    token = _register_and_login()
    client_id = _create_client(token, "COT Cliente Upd", "905555555")
    quote_id = test_create_quote()
    resp = client.put(
        f"/api/v1/quotes/{quote_id}",
        json={
            "observaciones": "Actualizada",
            "detalles": [
                {
                    "id_producto": 1,
                    "descripcion": "Producto actualizado",
                    "cantidad": 3,
                    "precio_unitario": 150.00,
                    "descuento": 0,
                }
            ],
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["observaciones"] == "Actualizada"
    assert float(data["subtotal"]) == 450.00


def test_change_status():
    token = _register_and_login()
    client_id = _create_client(token, "COT Cliente St", "906666666")
    quote_id = test_create_quote()
    resp = client.patch(
        f"/api/v1/quotes/{quote_id}/status",
        json={"estado": "enviada"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["estado"] == "enviada"


def test_change_status_invalid_transition():
    token = _register_and_login()
    client_id = _create_client(token, "COT Cliente BadSt", "907777777")
    quote_id = test_create_quote()
    resp = client.patch(
        f"/api/v1/quotes/{quote_id}/status",
        json={"estado": "aprobada"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422


def test_get_quotes_by_client():
    token = _register_and_login()
    client_id = _create_client(token, "COT Cliente ByCl", "908888888")
    _create_quote(token, client_id)
    resp = client.get(
        f"/api/v1/clients/{client_id}/quotes",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1
    for q in data["items"]:
        assert q["id_cliente"] == client_id


def test_delete_quote():
    token = _register_and_login()
    client_id = _create_client(token, "COT Cliente Del", "909999999")
    quote_id = test_create_quote()
    resp = client.delete(
        f"/api/v1/quotes/{quote_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 204
    get_resp = client.get(
        f"/api/v1/quotes/{quote_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert get_resp.status_code == 404


def test_filter_quotes_by_estado():
    token = _register_and_login()
    client_id = _create_client(token, "COT Cliente FilEst", "910000001")
    _create_quote(token, client_id)
    resp = client.get(
        "/api/v1/quotes?estado=borrador",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert all(q["estado"] == "borrador" for q in data["items"])
