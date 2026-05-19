from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.responses import Response, StreamingResponse, HTMLResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.adapters.dependencies import get_db, require_any_authenticated, require_admin
from app.application.services.documentacion_service import DocumentacionService
from app.infrastructure.repositories.product_model import ProductModel
from app.infrastructure.repositories.cliente_model import ClienteModel
from app.infrastructure.repositories.proveedor_model import ProveedorModel
from app.infrastructure.repositories.cotizacion_model import CotizacionModel, DetalleCotizacionModel
from app.infrastructure.repositories.venta_model import VentaModel, DetalleVentaModel
from app.infrastructure.repositories.compra_model import CompraModel, DetalleCompraModel
from app.infrastructure.repositories.movement_model import MovementModel
from app.infrastructure.repositories.admin_model import EmpresaModel

router = APIRouter()

ENTITY_MAP: dict[str, tuple] = {
    "producto": (ProductModel, [
        "id_producto", "nombre", "descripcion", "unidad_medida",
        "precio_unitario", "stock_actual", "stock_minimo", "activo",
    ]),
    "cliente": (ClienteModel, [
        "id_cliente", "tipo_cliente", "nombre_razon_social", "nit_cc",
        "telefono", "email", "ciudad", "estado",
    ]),
    "proveedor": (ProveedorModel, [
        "id_proveedor", "nombre_empresa", "nit", "contacto",
        "telefono", "email", "ciudad", "estado",
    ]),
    "cotizacion": (CotizacionModel, [
        "id_cotizacion", "numero_consecutivo", "id_cliente",
        "fecha_emision", "estado", "subtotal", "impuestos", "descuento", "total",
    ]),
    "venta": (VentaModel, [
        "id_orden_venta", "numero_orden", "id_cliente",
        "fecha_venta", "estado", "total",
    ]),
    "compra": (CompraModel, [
        "id_orden_compra", "numero_orden", "id_proveedor",
        "fecha", "estado", "total",
    ]),
    "movimiento": (MovementModel, [
        "id_movimiento", "id_producto", "tipo", "cantidad",
        "referencia", "fecha", "nota",
    ]),
}

ENTITY_LABELS = {
    "producto": "Productos",
    "cliente": "Clientes",
    "proveedor": "Proveedores",
    "cotizacion": "Cotizaciones",
    "venta": "Ventas",
    "compra": "Compras",
    "movimiento": "Movimientos de Inventario",
}


def _get_model_and_columns(entidad: str):
    entry = ENTITY_MAP.get(entidad)
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid entity '{entidad}'. Valid: {', '.join(sorted(ENTITY_MAP))}",
        )
    return entry


async def _fetch_data(db: AsyncSession, model, column_names: list[str], limit: int, skip: int):
    cols = [getattr(model, c) for c in column_names if hasattr(model, c)]
    stmt = select(*cols).order_by(model.id_producto if hasattr(model, "id_producto") else None)
    result = await db.execute(stmt.offset(skip).limit(limit))
    rows = result.all()
    return [dict(zip(column_names, row)) for row in rows]


@router.get(
    "/export/{entidad}/csv",
    dependencies=[Depends(require_any_authenticated)],
    summary="Export entity data as CSV",
)
async def export_csv(
    entidad: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(1000, ge=1, le=10000),
    db: AsyncSession = Depends(get_db),
):
    model, columnas = _get_model_and_columns(entidad)
    datos = await _fetch_data(db, model, columnas, limit, skip)
    contenido = DocumentacionService.exportar_csv(datos, columnas)
    nombre_archivo = f"{entidad}_{__import__('datetime').datetime.now().strftime('%Y%m%d')}.csv"
    return StreamingResponse(
        iter([contenido]),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{nombre_archivo}"'},
    )


@router.get(
    "/export/{entidad}/excel",
    dependencies=[Depends(require_any_authenticated)],
    summary="Export entity data as Excel",
)
async def export_excel(
    entidad: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(1000, ge=1, le=10000),
    db: AsyncSession = Depends(get_db),
):
    model, columnas = _get_model_and_columns(entidad)
    datos = await _fetch_data(db, model, columnas, limit, skip)
    try:
        output = DocumentacionService.exportar_excel(datos, columnas)
    except ImportError as e:
        raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=str(e))
    nombre_archivo = f"{entidad}_{__import__('datetime').datetime.now().strftime('%Y%m%d')}.xlsx"
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{nombre_archivo}"'},
    )


@router.get(
    "/export/{entidad}/html",
    response_class=HTMLResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Export entity data as printable HTML",
)
async def export_html(
    entidad: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db),
):
    model, columnas = _get_model_and_columns(entidad)
    datos = await _fetch_data(db, model, columnas, limit, skip)
    titulo = ENTITY_LABELS.get(entidad, entidad.capitalize())
    html = DocumentacionService.generar_reporte_html(titulo, columnas, datos)
    return HTMLResponse(content=html)


@router.get(
    "/export/comprobante/{entidad}/{id_entidad}",
    response_class=HTMLResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Generate a printable receipt/comprobante for an entity",
)
async def comprobante_html(
    entidad: str,
    id_entidad: int,
    db: AsyncSession = Depends(get_db),
):
    from datetime import datetime

    empresa = None
    rs = await db.execute(select(EmpresaModel).limit(1))
    emp_model = rs.scalar_one_or_none()
    if emp_model:
        empresa = {
            "Empresa": emp_model.nombre,
            "NIT": emp_model.nit,
            "Dirección": emp_model.direccion or "",
            "Teléfono": emp_model.telefono or "",
        }

    if entidad in ("cotizacion", "venta", "compra"):
        if entidad == "cotizacion":
            model_cls = CotizacionModel
            det_model_cls = DetalleCotizacionModel
            fk_field = "id_cotizacion"
            titulo = "COTIZACIÓN"
        elif entidad == "venta":
            model_cls = VentaModel
            det_model_cls = DetalleVentaModel
            fk_field = "id_orden_venta"
            titulo = "COMPROBANTE DE VENTA"
        else:
            model_cls = CompraModel
            det_model_cls = DetalleCompraModel
            fk_field = "id_orden_compra"
            titulo = "COMPROBANTE DE COMPRA"

        result = await db.execute(select(model_cls).where(model_cls.id_cotizacion == id_entidad if hasattr(model_cls, "id_cotizacion") else ...))
        try:
            pk_col = [c for c in model_cls.__table__.primary_key.columns][0].name
        except Exception:
            pk_col = "id"
        result = await db.execute(select(model_cls).where(getattr(model_cls, pk_col) == id_entidad))
        ent = result.scalar_one_or_none()
        if not ent:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"{entidad} with id {id_entidad} not found")

        ent_dict = {c.name: str(getattr(ent, c.name) or "") for c in model_cls.__table__.columns}
        det_result = await db.execute(
            select(det_model_cls).where(getattr(det_model_cls, fk_field) == id_entidad)
        )
        detalles = det_result.scalars().all()

        encabezado = dict(empresa or {})
        for c in model_cls.__table__.columns:
            if c.name not in ("id_" + entidad, "created_at", "updated_at", "valor_anterior", "valor_nuevo"):
                val = str(getattr(ent, c.name) or "")
                encabezado[c.name.replace("_", " ").title()] = val

        lineas = []
        for d in detalles:
            d_dict = {c.name: getattr(d, c.name) for c in det_model_cls.__table__.columns}
            lineas.append({
                "descripcion": d_dict.get("descripcion", str(d_dict.get("id_producto", ""))),
                "cantidad": str(d_dict.get("cantidad", "")),
                "precio_unitario": str(d_dict.get("precio_unitario", d_dict.get("costo_unitario", ""))),
                "descuento": str(d_dict.get("descuento", 0)),
                "subtotal": str(d_dict.get("subtotal", "")),
            })

        totales = {}
        if hasattr(ent, "subtotal") and ent.subtotal:
            totales["Subtotal"] = str(ent.subtotal)
        if hasattr(ent, "impuestos") and ent.impuestos:
            totales["Impuestos"] = str(ent.impuestos)
        if hasattr(ent, "descuento") and ent.descuento:
            totales["Descuento"] = str(ent.descuento)
        if hasattr(ent, "total") and ent.total:
            totales["Total"] = str(ent.total)

        html = DocumentacionService.generar_comprobante_html(titulo, encabezado, lineas, totales)
        return HTMLResponse(content=html)

    raise HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail=f"Comprobante not supported for entity '{entidad}'. Valid: cotizacion, venta, compra",
    )
