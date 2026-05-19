from datetime import datetime
from decimal import Decimal

from app.core.exceptions import ConflictError, NotFoundError
from app.domain.entities.orden_compra import OrdenCompra, DetalleOrdenCompra
from app.domain.entities.inventory_movement import InventoryMovement
from app.domain.ports.compra_repository import CompraRepository
from app.domain.ports.product_repository import ProductRepository
from app.domain.ports.movement_repository import MovementRepository
from app.domain.value_objects.estado_compra import EstadoCompra
from app.domain.value_objects.movement_type import MovementType


class CompraService:
    def __init__(
        self,
        compra_repo: CompraRepository,
        product_repo: ProductRepository,
        movement_repo: MovementRepository,
    ):
        self.compra_repo = compra_repo
        self.product_repo = product_repo
        self.movement_repo = movement_repo

    async def _register_stock_entry(
        self, detalles: list[DetalleOrdenCompra], id_usuario: int, referencia: str
    ) -> None:
        for detalle in detalles:
            product = await self.product_repo.get_by_id(detalle.id_producto)
            if not product:
                raise NotFoundError(f"Product {detalle.id_producto} not found")

            new_stock = product.stock_actual + detalle.cantidad
            await self.product_repo.update_stock(detalle.id_producto, new_stock)

            movement = InventoryMovement(
                id_producto=detalle.id_producto,
                tipo=MovementType.IN,
                cantidad=detalle.cantidad,
                referencia=referencia,
                id_usuario=id_usuario,
                nota=f"Compra {referencia} - {detalle.descripcion or ''}",
            )
            await self.movement_repo.create(movement)

    async def create_orden(
        self,
        id_proveedor: int,
        id_usuario: int,
        detalles_data: list[dict],
        observaciones: str | None = None,
    ) -> OrdenCompra:
        numero = await self.compra_repo.get_next_numero()

        detalles = []
        for d in detalles_data:
            cantidad = d.get("cantidad", 1)
            costo = Decimal(str(d["costo_unitario"]))
            detalle = DetalleOrdenCompra(
                id_producto=d["id_producto"],
                descripcion=d.get("descripcion"),
                cantidad=cantidad,
                costo_unitario=costo,
                descuento=Decimal(str(d.get("descuento", 0))),
                subtotal=Decimal(str(cantidad)) * costo,
            )
            detalles.append(detalle)

        total = sum(d.subtotal for d in detalles)

        orden = OrdenCompra(
            numero_orden=numero,
            id_proveedor=id_proveedor,
            id_usuario=id_usuario,
            fecha=datetime.utcnow(),
            estado=EstadoCompra.BORRADOR,
            total=total,
            observaciones=observaciones,
            detalles=detalles,
        )
        return await self.compra_repo.create(orden)

    async def get_ordenes(
        self,
        skip: int = 0,
        limit: int = 100,
        id_proveedor: int | None = None,
        estado: EstadoCompra | None = None,
    ):
        items = await self.compra_repo.get_all(
            skip=skip, limit=limit, id_proveedor=id_proveedor, estado=estado
        )
        total = await self.compra_repo.count(id_proveedor=id_proveedor, estado=estado)
        return {"items": items, "total": total, "skip": skip, "limit": limit}

    async def get_orden(self, id_orden_compra: int) -> OrdenCompra:
        orden = await self.compra_repo.get_by_id(id_orden_compra)
        if not orden:
            raise NotFoundError("Purchase order not found")
        return orden

    async def update_orden(
        self,
        id_orden_compra: int,
        id_proveedor: int | None = None,
        observaciones: str | None = None,
        estado: EstadoCompra | None = None,
        detalles_data: list[dict] | None = None,
    ) -> OrdenCompra:
        orden = await self.compra_repo.get_by_id(id_orden_compra)
        if not orden:
            raise NotFoundError("Purchase order not found")

        if orden.estado not in (EstadoCompra.BORRADOR, EstadoCompra.ENVIADA):
            raise ConflictError("Only borrador or enviada orders can be edited")

        if id_proveedor is not None:
            orden.id_proveedor = id_proveedor
        if observaciones is not None:
            orden.observaciones = observaciones
        if estado is not None:
            orden.estado = estado

        if detalles_data is not None:
            nuevos_detalles = []
            for d in detalles_data:
                cantidad = d.get("cantidad", 1)
                costo = Decimal(str(d["costo_unitario"]))
                detalle = DetalleOrdenCompra(
                    id_producto=d["id_producto"],
                    descripcion=d.get("descripcion"),
                    cantidad=cantidad,
                    costo_unitario=costo,
                    descuento=Decimal(str(d.get("descuento", 0))),
                    subtotal=Decimal(str(cantidad)) * costo,
                )
                nuevos_detalles.append(detalle)
            orden.detalles = nuevos_detalles
            orden.total = sum(d.subtotal for d in nuevos_detalles)

        return await self.compra_repo.update(orden)

    async def recibir_orden(self, id_orden_compra: int, id_usuario: int, parcial: bool = False) -> OrdenCompra:
        orden = await self.compra_repo.get_by_id(id_orden_compra)
        if not orden:
            raise NotFoundError("Purchase order not found")

        if orden.estado in (EstadoCompra.RECIBIDA, EstadoCompra.CANCELADA):
            raise ConflictError(f"Cannot receive order in state '{orden.estado.value}'")

        await self._register_stock_entry(
            orden.detalles, id_usuario, orden.numero_orden or f"COM-{id_orden_compra}"
        )

        resultado = await self.compra_repo.recibir_orden(id_orden_compra, parcial=parcial)
        if resultado is None:
            raise NotFoundError("Purchase order not found")
        return resultado

    async def cancelar_orden(self, id_orden_compra: int) -> OrdenCompra:
        orden = await self.compra_repo.get_by_id(id_orden_compra)
        if not orden:
            raise NotFoundError("Purchase order not found")

        if orden.estado == EstadoCompra.CANCELADA:
            raise ConflictError("Order is already cancelled")

        if orden.estado == EstadoCompra.RECIBIDA:
            raise ConflictError("Cannot cancel a fully received order")

        resultado = await self.compra_repo.cancelar(id_orden_compra)
        if resultado is None:
            raise NotFoundError("Purchase order not found")
        return resultado
