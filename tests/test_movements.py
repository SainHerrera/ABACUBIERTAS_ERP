from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _register_and_login():
    client.post(
        "/api/v1/register",
        json={"email": "mov-test@example.com", "password": "testpass123", "nombre": "Mov Test", "rol": "admin"},
    )
    resp = client.post(
        "/api/v1/login",
        json={"email": "mov-test@example.com", "password": "testpass123"},
    )
    return resp.json()["access_token"]


def _create_product(token, nombre="Movement Test Product", stock_inicial=100):
    resp = client.post(
        "/api/v1/products",
        json={
            "nombre": nombre,
            "descripcion": "Test product for movements",
            "unidad_medida": "unidad",
            "precio_unitario": 1000.00,
            "stock_inicial": stock_inicial,
            "stock_minimo": 10,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    return resp.json()["id_producto"]


def test_register_entry():
    token = _register_and_login()
    product_id = _create_product(token, "Entry Test Product", stock_inicial=0)

    resp = client.post(
        "/api/v1/movements/entry",
        json={"product_id": product_id, "quantity": 50, "reference": "OC-001", "note": "Test entry"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["tipo"] == "entrada"
    assert data["cantidad"] == 50
    assert data["id_producto"] == product_id

    get_resp = client.get(
        f"/api/v1/products/{product_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert get_resp.json()["stock_actual"] == 50


def test_register_output():
    token = _register_and_login()
    product_id = _create_product(token, "Output Test Product", stock_inicial=100)

    resp = client.post(
        "/api/v1/movements/output",
        json={"product_id": product_id, "quantity": 30, "reference": "OV-001", "note": "Test output"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["tipo"] == "salida"
    assert data["cantidad"] == 30

    get_resp = client.get(
        f"/api/v1/products/{product_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert get_resp.json()["stock_actual"] == 70


def test_register_output_insufficient_stock():
    token = _register_and_login()
    product_id = _create_product(token, "Insufficient Stock Product", stock_inicial=10)

    resp = client.post(
        "/api/v1/movements/output",
        json={"product_id": product_id, "quantity": 9999, "reference": "FAIL", "note": "Should fail"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 409


def test_register_adjustment():
    token = _register_and_login()
    product_id = _create_product(token, "Adjustment Test Product", stock_inicial=50)

    resp = client.post(
        "/api/v1/movements/adjustment",
        json={"product_id": product_id, "quantity": 80, "reference": "INV-COUNT", "note": "Physical count"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["tipo"] == "ajuste"
    assert data["cantidad"] == 80

    get_resp = client.get(
        f"/api/v1/products/{product_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert get_resp.json()["stock_actual"] == 80


def test_movement_history_filters():
    token = _register_and_login()
    product_id = _create_product(token, "History Filter Product", stock_inicial=0)

    client.post(
        "/api/v1/movements/entry",
        json={"product_id": product_id, "quantity": 100, "reference": "H1", "note": "Entry for history"},
        headers={"Authorization": f"Bearer {token}"},
    )
    client.post(
        "/api/v1/movements/output",
        json={"product_id": product_id, "quantity": 20, "reference": "H2", "note": "Output for history"},
        headers={"Authorization": f"Bearer {token}"},
    )

    resp = client.get(
        f"/api/v1/movements?product_id={product_id}&skip=0&limit=50",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 2
    assert len(data["items"]) >= 2

    resp_all = client.get(
        "/api/v1/movements?skip=0&limit=50",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp_all.status_code == 200


def test_negative_quantity_rejected():
    token = _register_and_login()
    product_id = _create_product(token, "Negative Qty Product", stock_inicial=50)

    resp = client.post(
        "/api/v1/movements/entry",
        json={"product_id": product_id, "quantity": -5, "reference": "NEG", "note": "Negative quantity"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422

    resp = client.post(
        "/api/v1/movements/output",
        json={"product_id": product_id, "quantity": 0, "reference": "ZERO", "note": "Zero quantity"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422


def test_stock_cannot_go_negative():
    token = _register_and_login()
    product_id = _create_product(token, "No Negative Stock", stock_inicial=5)

    resp = client.post(
        "/api/v1/movements/output",
        json={"product_id": product_id, "quantity": 5, "reference": "DRAIN", "note": "Drain all stock"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201

    get_resp = client.get(
        f"/api/v1/products/{product_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert get_resp.json()["stock_actual"] == 0

    resp = client.post(
        "/api/v1/movements/output",
        json={"product_id": product_id, "quantity": 1, "reference": "FAIL2", "note": "Should fail, stock is 0"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 409
