from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _register_and_login():
    client.post(
        "/api/v1/register",
        json={"email": "rp-test@example.com", "password": "testpass123", "nombre": "Rp Test", "rol": "admin"},
    )
    resp = client.post(
        "/api/v1/login",
        json={"email": "rp-test@example.com", "password": "testpass123"},
    )
    return resp.json()["access_token"]


def test_inventory_report():
    token = _register_and_login()
    resp = client.get(
        "/api/v1/reports/inventory",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)


def test_low_stock_report():
    token = _register_and_login()
    resp = client.get(
        "/api/v1/reports/low-stock",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    for item in data:
        assert item["stock_actual"] <= item["stock_minimo"]


def test_sales_report():
    token = _register_and_login()
    resp = client.get(
        "/api/v1/reports/sales?year=2026",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)


def test_sales_report_default_year():
    token = _register_and_login()
    resp = client.get(
        "/api/v1/reports/sales",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200


def test_purchases_report():
    token = _register_and_login()
    resp = client.get(
        "/api/v1/reports/purchases?year=2026",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)


def test_dashboard():
    token = _register_and_login()
    resp = client.get(
        "/api/v1/dashboard",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "total_ventas_mes" in data
    assert "total_compras_mes" in data
    assert "productos_stock_critico" in data
    assert "cotizaciones_pendientes" in data
    assert "ordenes_pendientes" in data


def test_dashboard_types():
    token = _register_and_login()
    resp = client.get(
        "/api/v1/dashboard",
        headers={"Authorization": f"Bearer {token}"},
    )
    data = resp.json()
    assert isinstance(data["total_ventas_mes"], (int, float))
    assert isinstance(data["cantidad_ventas_mes"], int)
    assert isinstance(data["productos_stock_critico"], int)
