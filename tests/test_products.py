from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _register_and_login():
    client.post(
        "/api/v1/register",
        json={"email": "inv-test@example.com", "password": "testpass123", "nombre": "Inv Test", "rol": "admin"},
    )
    resp = client.post(
        "/api/v1/login",
        json={"email": "inv-test@example.com", "password": "testpass123"},
    )
    return resp.json()["access_token"]


def _create_product(token, nombre="Test Product", stock_inicial=0, stock_minimo=10):
    resp = client.post(
        "/api/v1/products",
        json={
            "nombre": nombre,
            "descripcion": "Test description",
            "unidad_medida": "unidad",
            "precio_unitario": 1000.00,
            "stock_inicial": stock_inicial,
            "stock_minimo": stock_minimo,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    return resp


def test_create_product():
    token = _register_and_login()
    resp = _create_product(token, "Producto Test Unico")
    assert resp.status_code == 201
    data = resp.json()
    assert data["nombre"] == "Producto Test Unico"
    assert data["stock_actual"] == 0
    assert data["status"] == "low"
    assert data["low_stock"] is True
    return data["id_producto"]


def test_create_duplicate_product_raises_conflict():
    token = _register_and_login()
    nombre = "Producto Duplicado Test"
    _create_product(token, nombre)
    resp = _create_product(token, nombre)
    assert resp.status_code == 409


def test_get_products_with_pagination():
    token = _register_and_login()
    _create_product(token, "Producto Paginacion 1")
    resp = client.get(
        "/api/v1/products?skip=0&limit=1",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data
    assert "skip" in data
    assert "limit" in data
    assert len(data["items"]) <= 1


def test_get_products_with_search():
    token = _register_and_login()
    _create_product(token, "BuscarEsteProducto")
    resp = client.get(
        "/api/v1/products?search=BuscarEste",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1
    assert "BuscarEsteProducto" in [p["nombre"] for p in data["items"]]


def test_get_product_by_id():
    token = _register_and_login()
    create_resp = _create_product(token, "Producto GetById")
    product_id = create_resp.json()["id_producto"]
    resp = client.get(
        f"/api/v1/products/{product_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["id_producto"] == product_id
    assert data["nombre"] == "Producto GetById"


def test_update_product():
    token = _register_and_login()
    create_resp = _create_product(token, "Producto Update")
    product_id = create_resp.json()["id_producto"]
    resp = client.put(
        f"/api/v1/products/{product_id}",
        json={"stock_minimo": 20, "precio_unitario": 5000.00},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["stock_minimo"] == 20
    assert data["precio_unitario"] == 5000.00


def test_delete_product_soft_delete_with_movements():
    token = _register_and_login()
    create_resp = _create_product(token, "Producto Delete Con Movimientos", stock_inicial=50)
    product_id = create_resp.json()["id_producto"]

    client.post(
        "/api/v1/movements/output",
        json={"product_id": product_id, "quantity": 5, "reference": "TEST", "note": "Test output"},
        headers={"Authorization": f"Bearer {token}"},
    )

    resp = client.delete(
        f"/api/v1/products/{product_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 204

    get_resp = client.get(
        f"/api/v1/products/{product_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert get_resp.status_code == 404


def test_delete_product_hard_delete_without_movements():
    token = _register_and_login()
    create_resp = _create_product(token, "Producto Hard Delete", stock_inicial=0)
    product_id = create_resp.json()["id_producto"]

    resp = client.delete(
        f"/api/v1/products/{product_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 204


def test_low_stock_status():
    token = _register_and_login()
    create_resp = _create_product(token, "Producto Low Stock", stock_inicial=3, stock_minimo=10)
    data = create_resp.json()
    assert data["stock_actual"] == 3
    assert data["stock_minimo"] == 10
    assert data["status"] == "low"
    assert data["low_stock"] is True


def test_normal_stock_status():
    token = _register_and_login()
    create_resp = _create_product(token, "Producto Normal Stock", stock_inicial=50, stock_minimo=10)
    data = create_resp.json()
    assert data["stock_actual"] == 50
    assert data["stock_minimo"] == 10
    assert data["status"] == "normal"
    assert data["low_stock"] is False
