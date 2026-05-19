from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _login_admin():
    client.post(
        "/api/v1/register",
        json={"email": "exp-admin@example.com", "password": "testpass123", "nombre": "Exp Admin", "rol": "admin"},
    )
    resp = client.post(
        "/api/v1/login",
        json={"email": "exp-admin@example.com", "password": "testpass123"},
    )
    return resp.json()["access_token"]


def _login_ventas():
    client.post(
        "/api/v1/register",
        json={"email": "exp-ventas@example.com", "password": "testpass123", "nombre": "Exp Ventas", "rol": "ventas"},
    )
    resp = client.post(
        "/api/v1/login",
        json={"email": "exp-ventas@example.com", "password": "testpass123"},
    )
    return resp.json()["access_token"]


def test_export_csv_invalid_entity():
    token = _login_admin()
    resp = client.get(
        "/api/v1/export/invalida/csv",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422


def test_export_csv_productos():
    token = _login_admin()
    resp = client.get(
        "/api/v1/export/producto/csv?limit=5",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "text/csv"
    assert "Content-Disposition" in resp.headers
    assert resp.headers["Content-Disposition"].startswith("attachment")


def test_export_csv_clientes():
    token = _login_admin()
    resp = client.get(
        "/api/v1/export/cliente/csv",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "text/csv"


def test_export_csv_proveedores():
    token = _login_admin()
    resp = client.get(
        "/api/v1/export/proveedor/csv",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200


def test_export_csv_cotizaciones():
    token = _login_admin()
    resp = client.get(
        "/api/v1/export/cotizacion/csv",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200


def test_export_csv_ventas():
    token = _login_admin()
    resp = client.get(
        "/api/v1/export/venta/csv",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200


def test_export_csv_compras():
    token = _login_admin()
    resp = client.get(
        "/api/v1/export/compra/csv",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200


def test_export_csv_movimientos():
    token = _login_admin()
    resp = client.get(
        "/api/v1/export/movimiento/csv",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200


def test_export_excel_productos():
    token = _login_admin()
    resp = client.get(
        "/api/v1/export/producto/excel",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code in (200, 501)


def test_export_html_productos():
    token = _login_admin()
    resp = client.get(
        "/api/v1/export/producto/html?limit=5",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]
    assert "Productos" in resp.text


def test_export_html_clientes():
    token = _login_admin()
    resp = client.get(
        "/api/v1/export/cliente/html",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert "Clientes" in resp.text


def test_comprobante_cotizacion_not_found():
    token = _login_admin()
    resp = client.get(
        "/api/v1/export/comprobante/cotizacion/99999",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 404


def test_comprobante_venta_not_found():
    token = _login_admin()
    resp = client.get(
        "/api/v1/export/comprobante/venta/99999",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 404


def test_comprobante_compra_not_found():
    token = _login_admin()
    resp = client.get(
        "/api/v1/export/comprobante/compra/99999",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 404


def test_comprobante_invalid_entity():
    token = _login_admin()
    resp = client.get(
        "/api/v1/export/comprobante/producto/1",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422


def test_authenticated_user_can_export():
    token = _login_ventas()
    resp = client.get(
        "/api/v1/export/producto/csv",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
