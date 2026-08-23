from datetime import datetime, timedelta
from decimal import Decimal

from app.core.exceptions import ConflictError, NotFoundError
from app.domain.entities.orden_venta import OrdenVenta, DetalleOrdenVenta
from app.domain.entities.inventory_movement import InventoryMovement
from app.domain.ports.venta_repository import VentaRepository
from app.domain.ports.product_repository import ProductRepository
from app.domain.ports.movement_repository import MovementRepository
from app.domain.ports.cotizacion_repository import CotizacionRepository
from app.domain.value_objects.estado_venta import EstadoVenta
from app.domain.value_objects.estado_cotizacion import EstadoCotizacion
from app.domain.value_objects.movement_type import MovementType


class InsufficientStockError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class VentaService:
    def __init__(
        self,
        venta_repo: VentaRepository,
        product_repo: ProductRepository,
        movement_repo: MovementRepository,
        cotizacion_repo: CotizacionRepository | None = None,
    ):
        self.venta_repo = venta_repo
        self.product_repo = product_repo
        self.movement_repo = movement_repo
        self.cotizacion_repo = cotizacion_repo

    async def _validate_and_deduct_stock(
        self, detalles: list[DetalleOrdenVenta], id_usuario: int, referencia: str
    ) -> None:
        for detalle in detalles:
            product = await self.product_repo.get_by_id(detalle.id_producto)
            if not product:
                raise NotFoundError(f"Product {detalle.id_producto} not found")
            if product.stock_actual < detalle.cantidad:
                raise InsufficientStockError(
                    f"Insufficient stock for '{product.nombre}': "
                    f"available {product.stock_actual}, requested {detalle.cantidad}"
                )
            new_stock = product.stock_actual - detalle.cantidad
            await self.product_repo.update_stock(detalle.id_producto, new_stock)

            movement = InventoryMovement(
                id_producto=detalle.id_producto,
                tipo=MovementType.OUT,
                cantidad=detalle.cantidad,
                referencia=referencia,
                id_usuario=id_usuario,
                nota=f"Venta {referencia} - {detalle.descripcion or ''}",
            )
            await self.movement_repo.create(movement)

    async def _restore_stock(
        self, detalles: list[DetalleOrdenVenta], id_usuario: int, referencia: str
    ) -> None:
        for detalle in detalles:
            product = await self.product_repo.get_by_id(detalle.id_producto)
            if not product:
                continue
            new_stock = product.stock_actual + detalle.cantidad
            await self.product_repo.update_stock(detalle.id_producto, new_stock)

            movement = InventoryMovement(
                id_producto=detalle.id_producto,
                tipo=MovementType.IN,
                cantidad=detalle.cantidad,
                referencia=referencia,
                id_usuario=id_usuario,
                nota=f"Cancelación venta {referencia} - {detalle.descripcion or ''}",
            )
            await self.movement_repo.create(movement)

    async def create_venta(
        self,
        id_cliente: int,
        id_usuario: int,
        detalles_data: list[dict],
        observaciones: str | None = None,
    ) -> OrdenVenta:
        numero = await self.venta_repo.get_next_numero()

        detalles = []
        for d in detalles_data:
            detalle = DetalleOrdenVenta(
                id_producto=d["id_producto"],
                descripcion=d.get("descripcion"),
                cantidad=d.get("cantidad", 1),
                precio_unitario=Decimal(str(d["precio_unitario"])),
                descuento=Decimal(str(d.get("descuento", 0))),
                subtotal=Decimal(str(d.get("cantidad", 1))) * Decimal(str(d["precio_unitario"])) * (1 - Decimal(str(d.get("descuento", 0))) / 100),
            )
            detalles.append(detalle)

        total = sum(d.subtotal for d in detalles)

        await self._validate_and_deduct_stock(detalles, id_usuario, numero)

        venta = OrdenVenta(
            numero_orden=numero,
            id_cliente=id_cliente,
            id_usuario=id_usuario,
            fecha_venta=datetime.utcnow(),
            estado=EstadoVenta.PENDIENTE,
            total=total,
            observaciones=observaciones,
            detalles=detalles,
        )
        return await self.venta_repo.create(venta)

    async def convertir_desde_cotizacion(
        self,
        id_cotizacion: int,
        id_usuario: int,
        observaciones: str | None = None,
    ) -> OrdenVenta:
        if not self.cotizacion_repo:
            raise ValueError("CotizacionRepository not available")

        cotizacion = await self.cotizacion_repo.get_by_id(id_cotizacion)
        if not cotizacion:
            raise NotFoundError("Cotizacion not found")

        if cotizacion.estado != EstadoCotizacion.APROBADA:
            raise ConflictError(
                f"Cannot convert cotizacion in state '{cotizacion.estado.value}'. Must be 'aprobada'"
            )

        existing = await self.venta_repo.get_by_cotizacion(id_cotizacion)
        if existing:
            raise ConflictError("Cotizacion has already been converted to a sale")

        numero = await self.venta_repo.get_next_numero()

        detalles = []
        for d in cotizacion.detalles:
            detalle = DetalleOrdenVenta(
                id_producto=d.id_producto,
                descripcion=d.descripcion,
                cantidad=d.cantidad,
                precio_unitario=d.precio_unitario,
                descuento=d.descuento,
                subtotal=d.subtotal,
            )
            detalles.append(detalle)

        # Cambiar el estado de la cotización a 'convertida'
        cotizacion.estado = EstadoCotizacion.CONVERTIDA
        await self.cotizacion_repo.update(cotizacion)

        total = cotizacion.total

        await self._validate_and_deduct_stock(detalles, id_usuario, numero)

        venta = OrdenVenta(
            numero_orden=numero,
            id_cliente=cotizacion.id_cliente,
            id_cotizacion=id_cotizacion,
            id_usuario=id_usuario,
            fecha_venta=datetime.utcnow(),
            estado=EstadoVenta.PENDIENTE,
            total=total,
            observaciones=observaciones or cotizacion.observaciones,
            detalles=detalles,
        )
        return await self.venta_repo.create(venta)

    async def get_ventas(
        self,
        skip: int = 0,
        limit: int = 100,
        id_cliente: int | None = None,
        estado: EstadoVenta | None = None,
    ):
        items = await self.venta_repo.get_all(
            skip=skip, limit=limit, id_cliente=id_cliente, estado=estado
        )
        total = await self.venta_repo.count(id_cliente=id_cliente, estado=estado)
        return {"items": items, "total": total, "skip": skip, "limit": limit}

    async def get_venta(self, id_orden_venta: int) -> OrdenVenta:
        venta = await self.venta_repo.get_by_id(id_orden_venta)
        if not venta:
            raise NotFoundError("Sale not found")
        return venta

    async def update_venta(
        self,
        id_orden_venta: int,
        observaciones: str | None = None,
        estado: EstadoVenta | None = None,
    ) -> OrdenVenta:
        venta = await self.venta_repo.get_by_id(id_orden_venta)
        if not venta:
            raise NotFoundError("Sale not found")

        if observaciones is not None:
            venta.observaciones = observaciones
        if estado is not None:
            if venta.estado == EstadoVenta.CANCELADA:
                raise ConflictError("Cannot update a cancelled sale")
            venta.estado = estado

        return await self.venta_repo.update(venta)

    async def cancelar_venta(self, id_orden_venta: int, id_usuario: int) -> OrdenVenta:
        venta = await self.venta_repo.get_by_id(id_orden_venta)
        if not venta:
            raise NotFoundError("Sale not found")

        if venta.estado == EstadoVenta.CANCELADA:
            raise ConflictError("Sale is already cancelled")

        await self._restore_stock(venta.detalles, id_usuario, venta.numero_orden or f"VEN-{id_orden_venta}")

        resultado = await self.venta_repo.cancelar(id_orden_venta)
        if resultado is None:
            raise NotFoundError("Sale not found")
        return resultado
