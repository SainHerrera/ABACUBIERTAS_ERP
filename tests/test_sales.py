from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _register_and_login():
    client.post(
        "/api/v1/register",
        json={"email": "sa-test@example.com", "password": "testpass123", "nombre": "Sa Test", "rol": "admin"},
    )
    resp = client.post(
        "/api/v1/login",
        json={"email": "sa-test@example.com", "password": "testpass123"},
    )
    return resp.json()["access_token"]


def _create_client(token, nombre="Sa Cliente", nit="911234567"):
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


def test_create_sale():
    token = _register_and_login()
    client_id = _create_client(token, "SA Cliente 1", "911111111")
    data = {
        "id_cliente": client_id,
        "detalles": [
            {
                "id_producto": 1,
                "descripcion": "Producto de prueba",
                "cantidad": 1,
                "precio_unitario": 100.00,
                "descuento": 0,
            }
        ],
    }
    resp = client.post(
        "/api/v1/sales",
        json=data,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["id_cliente"] == client_id
    assert data["estado"] == "pendiente"
    assert data["numero_orden"] is not None
    return data["id_orden_venta"]


def test_list_sales():
    token = _register_and_login()
    client_id = _create_client(token, "SA Cliente List", "912222222")
    client_id2 = _create_client(token, "SA Cliente List2", "912222223")
    resp = client.get(
        "/api/v1/sales",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data


def test_get_sale_by_id():
    token = _register_and_login()
    client_id = _create_client(token, "SA Cliente Get", "913333333")
    sale_id = test_create_sale()
    resp = client.get(
        f"/api/v1/sales/{sale_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["id_orden_venta"] == sale_id
    assert len(data["detalles"]) >= 1


def test_get_sale_not_found():
    token = _register_and_login()
    resp = client.get(
        "/api/v1/sales/99999",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 404


def test_update_sale():
    token = _register_and_login()
    client_id = _create_client(token, "SA Cliente Upd", "914444444")
    sale_id = test_create_sale()
    resp = client.put(
        f"/api/v1/sales/{sale_id}",
        json={"observaciones": "Venta actualizada", "estado": "entregada"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["observaciones"] == "Venta actualizada"
    assert data["estado"] == "entregada"


def test_cancel_sale():
    token = _register_and_login()
    client_id = _create_client(token, "SA Cliente Cancel", "915555555")
    sale_id = test_create_sale()
    resp = client.delete(
        f"/api/v1/sales/{sale_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["estado"] == "cancelada"


def test_cancel_already_cancelled_raises_conflict():
    token = _register_and_login()
    client_id = _create_client(token, "SA Cliente DblCancel", "916666666")
    sale_id = test_create_sale()
    client.delete(
        f"/api/v1/sales/{sale_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    resp = client.delete(
        f"/api/v1/sales/{sale_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 409


def test_filter_sales_by_estado():
    token = _register_and_login()
    client_id = _create_client(token, "SA Cliente Filtro", "917777777")
    resp = client.get(
        "/api/v1/sales?estado=pendiente",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert all(s["estado"] == "pendiente" for s in data["items"])
