from sqlalchemy import select, func as sa_func, extract
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.repositories.product_model import ProductModel
from app.infrastructure.repositories.venta_model import VentaModel
from app.infrastructure.repositories.compra_model import CompraModel
from app.infrastructure.repositories.cotizacion_model import CotizacionModel


class ReportsService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_inventory_report(self):
        result = await self.session.execute(
            select(ProductModel).where(ProductModel.activo == True).order_by(ProductModel.nombre)
        )
        products = result.scalars().all()
        return [
            {
                "id_producto": p.id_producto,
                "nombre": p.nombre,
                "descripcion": p.descripcion,
                "unidad_medida": p.unidad_medida,
                "precio_unitario": float(p.precio_unitario) if p.precio_unitario else 0,
                "stock_actual": p.stock_actual,
                "stock_minimo": p.stock_minimo,
                "status": "low" if p.stock_actual <= p.stock_minimo else "normal",
                "id_proveedor": p.id_proveedor,
            }
            for p in products
        ]

    async def get_low_stock_report(self):
        result = await self.session.execute(
            select(ProductModel)
            .where(ProductModel.activo == True, ProductModel.stock_actual <= ProductModel.stock_minimo)
            .order_by(ProductModel.stock_actual)
        )
        products = result.scalars().all()
        return [
            {
                "id_producto": p.id_producto,
                "nombre": p.nombre,
                "stock_actual": p.stock_actual,
                "stock_minimo": p.stock_minimo,
                "diferencia": p.stock_actual - p.stock_minimo,
            }
            for p in products
        ]

    async def get_monthly_sales(self, year: int):
        result = await self.session.execute(
            select(
                extract("month", VentaModel.fecha_venta).label("mes"),
                sa_func.sum(VentaModel.total).label("total"),
                sa_func.count(VentaModel.id_orden_venta).label("cantidad"),
            )
            .where(
                extract("year", VentaModel.fecha_venta) == year,
                VentaModel.estado != "cancelada",
            )
            .group_by(extract("month", VentaModel.fecha_venta))
            .order_by(extract("month", VentaModel.fecha_venta))
        )
        rows = result.all()
        return [
            {"mes": int(r.mes), "total": float(r.total), "cantidad": r.cantidad}
            for r in rows
        ]

    async def get_monthly_purchases(self, year: int):
        result = await self.session.execute(
            select(
                extract("month", CompraModel.fecha).label("mes"),
                sa_func.sum(CompraModel.total).label("total"),
                sa_func.count(CompraModel.id_orden_compra).label("cantidad"),
            )
            .where(
                extract("year", CompraModel.fecha) == year,
                CompraModel.estado.notin_(["cancelada", "borrador"]),
            )
            .group_by(extract("month", CompraModel.fecha))
            .order_by(extract("month", CompraModel.fecha))
        )
        rows = result.all()
        return [
            {"mes": int(r.mes), "total": float(r.total), "cantidad": r.cantidad}
            for r in rows
        ]

    async def get_dashboard(self):
        ventas_mes = await self.session.execute(
            select(
                sa_func.coalesce(sa_func.sum(VentaModel.total), 0),
                sa_func.count(VentaModel.id_orden_venta),
            )
            .where(
                extract("year", VentaModel.fecha_venta) == extract("year", sa_func.now()),
                extract("month", VentaModel.fecha_venta) == extract("month", sa_func.now()),
                VentaModel.estado != "cancelada",
            )
        )
        total_ventas, cant_ventas = ventas_mes.one()

        compras_mes = await self.session.execute(
            select(
                sa_func.coalesce(sa_func.sum(CompraModel.total), 0),
                sa_func.count(CompraModel.id_orden_compra),
            )
            .where(
                extract("year", CompraModel.fecha) == extract("year", sa_func.now()),
                extract("month", CompraModel.fecha) == extract("month", sa_func.now()),
                CompraModel.estado.notin_(["cancelada", "borrador"]),
            )
        )
        total_compras, cant_compras = compras_mes.one()

        stock_critico = await self.session.execute(
            select(sa_func.count(ProductModel.id_producto))
            .where(
                ProductModel.activo == True,
                ProductModel.stock_actual <= ProductModel.stock_minimo,
            )
        )
        cant_stock_critico = stock_critico.scalar()

        cotizaciones_pendientes = await self.session.execute(
            select(sa_func.count(CotizacionModel.id_cotizacion))
            .where(CotizacionModel.estado == "enviada")
        )
        cant_cot_pendientes = cotizaciones_pendientes.scalar()

        ordenes_pendientes = await self.session.execute(
            select(sa_func.count(VentaModel.id_orden_venta))
            .where(VentaModel.estado == "pendiente")
        )
        cant_ordenes_pendientes = ordenes_pendientes.scalar()

        return {
            "total_ventas_mes": float(total_ventas),
            "cantidad_ventas_mes": cant_ventas,
            "total_compras_mes": float(total_compras),
            "cantidad_compras_mes": cant_compras,
            "productos_stock_critico": cant_stock_critico,
            "cotizaciones_pendientes": cant_cot_pendientes,
            "ordenes_pendientes": cant_ordenes_pendientes,
        }
