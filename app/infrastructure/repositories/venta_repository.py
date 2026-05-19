from sqlalchemy import select, func as sa_func
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.orden_venta import OrdenVenta, DetalleOrdenVenta
from app.domain.ports.venta_repository import VentaRepository
from app.domain.value_objects.estado_venta import EstadoVenta
from app.infrastructure.repositories.venta_model import VentaModel, DetalleVentaModel


class VentaRepositoryImpl(VentaRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_detalle_entity(self, model: DetalleVentaModel) -> DetalleOrdenVenta:
        return DetalleOrdenVenta(
            id_detalle_venta=model.id_detalle_venta,
            id_orden_venta=model.id_orden_venta,
            id_producto=model.id_producto,
            descripcion=model.descripcion,
            cantidad=model.cantidad,
            precio_unitario=model.precio_unitario,
            descuento=model.descuento,
            subtotal=model.subtotal,
        )

    @staticmethod
    def _detalle_to_model(detalle: DetalleOrdenVenta) -> DetalleVentaModel:
        return DetalleVentaModel(
            id_detalle_venta=detalle.id_detalle_venta,
            id_orden_venta=detalle.id_orden_venta,
            id_producto=detalle.id_producto,
            descripcion=detalle.descripcion,
            cantidad=detalle.cantidad,
            precio_unitario=detalle.precio_unitario,
            descuento=detalle.descuento,
            subtotal=detalle.subtotal,
        )

    def _to_entity(self, model: VentaModel) -> OrdenVenta:
        return OrdenVenta(
            id_orden_venta=model.id_orden_venta,
            numero_orden=model.numero_orden,
            id_cliente=model.id_cliente,
            id_cotizacion=model.id_cotizacion,
            id_usuario=model.id_usuario,
            fecha_venta=model.fecha_venta if hasattr(model, 'fecha_venta') and model.fecha_venta else getattr(model, 'fecha', None),
            estado=EstadoVenta(model.estado),
            total=model.total,
            observaciones=model.observaciones,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    async def get_by_id(self, id_orden_venta: int) -> OrdenVenta | None:
        result = await self.session.execute(
            select(VentaModel).where(VentaModel.id_orden_venta == id_orden_venta)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return None
        venta = self._to_entity(instance)
        venta.detalles = await self._get_detalles(id_orden_venta)
        return venta

    async def get_by_numero(self, numero_orden: str) -> OrdenVenta | None:
        result = await self.session.execute(
            select(VentaModel).where(VentaModel.numero_orden == numero_orden)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return None
        venta = self._to_entity(instance)
        venta.detalles = await self._get_detalles(instance.id_orden_venta)
        return venta

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        id_cliente: int | None = None,
        estado: EstadoVenta | None = None,
    ) -> list[OrdenVenta]:
        query = select(VentaModel)

        if id_cliente is not None:
            query = query.where(VentaModel.id_cliente == id_cliente)
        if estado is not None:
            query = query.where(VentaModel.estado == estado.value)

        query = query.order_by(VentaModel.id_orden_venta.desc())
        result = await self.session.execute(query.offset(skip).limit(limit))
        models = result.scalars().all()

        ventas = []
        for m in models:
            v = self._to_entity(m)
            v.detalles = await self._get_detalles(m.id_orden_venta)
            ventas.append(v)
        return ventas

    async def count(
        self,
        id_cliente: int | None = None,
        estado: EstadoVenta | None = None,
    ) -> int:
        query = select(sa_func.count(VentaModel.id_orden_venta))

        if id_cliente is not None:
            query = query.where(VentaModel.id_cliente == id_cliente)
        if estado is not None:
            query = query.where(VentaModel.estado == estado.value)

        result = await self.session.execute(query)
        return result.scalar()

    async def get_by_cliente(self, id_cliente: int) -> list[OrdenVenta]:
        return await self.get_all(id_cliente=id_cliente)

    async def get_by_cotizacion(self, id_cotizacion: int) -> OrdenVenta | None:
        result = await self.session.execute(
            select(VentaModel).where(VentaModel.id_cotizacion == id_cotizacion)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return None
        venta = self._to_entity(instance)
        venta.detalles = await self._get_detalles(instance.id_orden_venta)
        return venta

    async def _get_detalles(self, id_orden_venta: int) -> list[DetalleOrdenVenta]:
        result = await self.session.execute(
            select(DetalleVentaModel).where(DetalleVentaModel.id_orden_venta == id_orden_venta)
        )
        return [self._to_detalle_entity(d) for d in result.scalars().all()]

    async def create(self, orden_venta: OrdenVenta) -> OrdenVenta:
        model = VentaModel(
            numero_orden=orden_venta.numero_orden,
            id_cliente=orden_venta.id_cliente,
            id_cotizacion=orden_venta.id_cotizacion,
            id_usuario=orden_venta.id_usuario,
            fecha_venta=orden_venta.fecha_venta,
            estado=orden_venta.estado.value,
            total=orden_venta.total,
            observaciones=orden_venta.observaciones,
        )
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)

        for detalle in orden_venta.detalles:
            detalle.id_orden_venta = model.id_orden_venta
            detalle_model = self._detalle_to_model(detalle)
            self.session.add(detalle_model)

        await self.session.flush()
        return await self.get_by_id(model.id_orden_venta)

    async def update(self, orden_venta: OrdenVenta) -> OrdenVenta:
        result = await self.session.execute(
            select(VentaModel).where(VentaModel.id_orden_venta == orden_venta.id_orden_venta)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            raise ValueError("OrdenVenta not found")

        instance.id_cliente = orden_venta.id_cliente
        instance.id_cotizacion = orden_venta.id_cotizacion
        instance.id_usuario = orden_venta.id_usuario
        instance.fecha_venta = orden_venta.fecha_venta
        instance.estado = orden_venta.estado.value
        instance.total = orden_venta.total
        instance.observaciones = orden_venta.observaciones

        await self.session.flush()

        result_det = await self.session.execute(
            select(DetalleVentaModel).where(DetalleVentaModel.id_orden_venta == orden_venta.id_orden_venta)
        )
        existing_detalles = result_det.scalars().all()
        for d in existing_detalles:
            await self.session.delete(d)

        for detalle in orden_venta.detalles:
            detalle.id_orden_venta = orden_venta.id_orden_venta
            detalle_model = self._detalle_to_model(detalle)
            self.session.add(detalle_model)

        await self.session.flush()
        return await self.get_by_id(orden_venta.id_orden_venta)

    async def cancelar(self, id_orden_venta: int) -> OrdenVenta | None:
        result = await self.session.execute(
            select(VentaModel).where(VentaModel.id_orden_venta == id_orden_venta)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return None
        instance.estado = EstadoVenta.CANCELADA.value
        await self.session.flush()
        return await self.get_by_id(id_orden_venta)

    async def get_next_numero(self) -> str:
        result = await self.session.execute(
            select(sa_func.max(VentaModel.id_orden_venta))
        )
        max_id = result.scalar() or 0
        return f"VEN-{max_id + 1:06d}"
