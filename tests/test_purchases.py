from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _register_and_login():
    client.post(
        "/api/v1/register",
        json={"email": "pc-test@example.com", "password": "testpass123", "nombre": "Pc Test", "rol": "admin"},
    )
    resp = client.post(
        "/api/v1/login",
        json={"email": "pc-test@example.com", "password": "testpass123"},
    )
    return resp.json()["access_token"]


def test_create_purchase():
    token = _register_and_login()
    data = {
        "id_proveedor": 1,
        "detalles": [
            {
                "id_producto": 1,
                "descripcion": "Producto de prueba",
                "cantidad": 10,
                "costo_unitario": 5000.00,
                "descuento": 0,
            }
        ],
    }
    resp = client.post(
        "/api/v1/purchases",
        json=data,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["id_proveedor"] == 1
    assert data["estado"] == "borrador"
    assert data["numero_orden"] is not None
    assert float(data["total"]) == 50000.00
    return data["id_orden_compra"]


def test_create_purchase_with_discount():
    token = _register_and_login()
    data = {
        "id_proveedor": 1,
        "observaciones": "Compra con descuento",
        "detalles": [
            {
                "id_producto": 1,
                "descripcion": "Producto con desc",
                "cantidad": 5,
                "costo_unitario": 10000.00,
                "descuento": 10.00,
            }
        ],
    }
    resp = client.post(
        "/api/v1/purchases",
        json=data,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert float(data["total"]) == 50000.00
    assert data["observaciones"] == "Compra con descuento"


def test_list_purchases():
    token = _register_and_login()
    resp = client.get(
        "/api/v1/purchases",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data


def test_get_purchase_by_id():
    token = _register_and_login()
    purchase_id = test_create_purchase()
    resp = client.get(
        f"/api/v1/purchases/{purchase_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["id_orden_compra"] == purchase_id
    assert len(data["detalles"]) >= 1


def test_get_purchase_not_found():
    token = _register_and_login()
    resp = client.get(
        "/api/v1/purchases/99999",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 404


def test_update_purchase():
    token = _register_and_login()
    purchase_id = test_create_purchase()
    resp = client.put(
        f"/api/v1/purchases/{purchase_id}",
        json={"observaciones": "Orden actualizada"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["observaciones"] == "Orden actualizada"


def test_cancel_purchase():
    token = _register_and_login()
    purchase_id = test_create_purchase()
    resp = client.delete(
        f"/api/v1/purchases/{purchase_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["estado"] == "cancelada"


def test_cancel_already_cancelled_raises_conflict():
    token = _register_and_login()
    purchase_id = test_create_purchase()
    client.delete(
        f"/api/v1/purchases/{purchase_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    resp = client.delete(
        f"/api/v1/purchases/{purchase_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 409


def test_receive_purchase():
    token = _register_and_login()
    purchase_id = test_create_purchase()
    resp = client.post(
        f"/api/v1/purchases/{purchase_id}/receive",
        json={"parcial": False},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["estado"] == "recibida"


def test_filter_purchases_by_estado():
    token = _register_and_login()
    resp = client.get(
        "/api/v1/purchases?estado=borrador",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert all(s["estado"] == "borrador" for s in data["items"])
