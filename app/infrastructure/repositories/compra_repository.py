from sqlalchemy import select, func as sa_func
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.orden_compra import OrdenCompra, DetalleOrdenCompra
from app.domain.ports.compra_repository import CompraRepository
from app.domain.value_objects.estado_compra import EstadoCompra
from app.infrastructure.repositories.compra_model import CompraModel, DetalleCompraModel


class CompraRepositoryImpl(CompraRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_detalle_entity(self, model: DetalleCompraModel) -> DetalleOrdenCompra:
        return DetalleOrdenCompra(
            id_detalle_compra=model.id_detalle_compra,
            id_orden_compra=model.id_orden_compra,
            id_producto=model.id_producto,
            descripcion=getattr(model, 'descripcion', None),
            cantidad=model.cantidad,
            costo_unitario=model.costo_unitario,
            descuento=getattr(model, 'descuento', 0),
            subtotal=model.subtotal,
        )

    @staticmethod
    def _detalle_to_model(detalle: DetalleOrdenCompra) -> DetalleCompraModel:
        return DetalleCompraModel(
            id_detalle_compra=detalle.id_detalle_compra,
            id_orden_compra=detalle.id_orden_compra,
            id_producto=detalle.id_producto,
            descripcion=detalle.descripcion,
            cantidad=detalle.cantidad,
            costo_unitario=detalle.costo_unitario,
            descuento=detalle.descuento,
            subtotal=detalle.subtotal,
        )

    def _to_entity(self, model: CompraModel) -> OrdenCompra:
        return OrdenCompra(
            id_orden_compra=model.id_orden_compra,
            numero_orden=model.numero_orden,
            id_proveedor=model.id_proveedor,
            id_usuario=model.id_usuario,
            fecha=model.fecha,
            estado=EstadoCompra(model.estado),
            total=model.total,
            observaciones=model.observaciones,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    async def get_by_id(self, id_orden_compra: int) -> OrdenCompra | None:
        result = await self.session.execute(
            select(CompraModel).where(CompraModel.id_orden_compra == id_orden_compra)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return None
        orden = self._to_entity(instance)
        orden.detalles = await self._get_detalles(id_orden_compra)
        return orden

    async def get_by_numero(self, numero_orden: str) -> OrdenCompra | None:
        result = await self.session.execute(
            select(CompraModel).where(CompraModel.numero_orden == numero_orden)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return None
        orden = self._to_entity(instance)
        orden.detalles = await self._get_detalles(instance.id_orden_compra)
        return orden

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        id_proveedor: int | None = None,
        estado: EstadoCompra | None = None,
    ) -> list[OrdenCompra]:
        query = select(CompraModel)

        if id_proveedor is not None:
            query = query.where(CompraModel.id_proveedor == id_proveedor)
        if estado is not None:
            query = query.where(CompraModel.estado == estado.value)

        query = query.order_by(CompraModel.id_orden_compra.desc())
        result = await self.session.execute(query.offset(skip).limit(limit))
        models = result.scalars().all()

        ordenes = []
        for m in models:
            o = self._to_entity(m)
            o.detalles = await self._get_detalles(m.id_orden_compra)
            ordenes.append(o)
        return ordenes

    async def count(
        self,
        id_proveedor: int | None = None,
        estado: EstadoCompra | None = None,
    ) -> int:
        query = select(sa_func.count(CompraModel.id_orden_compra))

        if id_proveedor is not None:
            query = query.where(CompraModel.id_proveedor == id_proveedor)
        if estado is not None:
            query = query.where(CompraModel.estado == estado.value)

        result = await self.session.execute(query)
        return result.scalar()

    async def _get_detalles(self, id_orden_compra: int) -> list[DetalleOrdenCompra]:
        result = await self.session.execute(
            select(DetalleCompraModel).where(DetalleCompraModel.id_orden_compra == id_orden_compra)
        )
        return [self._to_detalle_entity(d) for d in result.scalars().all()]

    async def create(self, orden: OrdenCompra) -> OrdenCompra:
        model = CompraModel(
            numero_orden=orden.numero_orden,
            id_proveedor=orden.id_proveedor,
            id_usuario=orden.id_usuario,
            fecha=orden.fecha,
            estado=orden.estado.value,
            total=orden.total,
            observaciones=orden.observaciones,
        )
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)

        for detalle in orden.detalles:
            detalle.id_orden_compra = model.id_orden_compra
            detalle_model = self._detalle_to_model(detalle)
            self.session.add(detalle_model)

        await self.session.flush()
        return await self.get_by_id(model.id_orden_compra)

    async def update(self, orden: OrdenCompra) -> OrdenCompra:
        result = await self.session.execute(
            select(CompraModel).where(CompraModel.id_orden_compra == orden.id_orden_compra)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            raise ValueError("OrdenCompra not found")

        instance.id_proveedor = orden.id_proveedor
        instance.id_usuario = orden.id_usuario
        instance.fecha = orden.fecha
        instance.estado = orden.estado.value
        instance.total = orden.total
        instance.observaciones = orden.observaciones

        await self.session.flush()

        result_det = await self.session.execute(
            select(DetalleCompraModel).where(DetalleCompraModel.id_orden_compra == orden.id_orden_compra)
        )
        existing_detalles = result_det.scalars().all()
        for d in existing_detalles:
            await self.session.delete(d)

        for detalle in orden.detalles:
            detalle.id_orden_compra = orden.id_orden_compra
            detalle_model = self._detalle_to_model(detalle)
            self.session.add(detalle_model)

        await self.session.flush()
        return await self.get_by_id(orden.id_orden_compra)

    async def recibir_orden(self, id_orden_compra: int, parcial: bool = False) -> OrdenCompra | None:
        result = await self.session.execute(
            select(CompraModel).where(CompraModel.id_orden_compra == id_orden_compra)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return None
        instance.estado = EstadoCompra.RECIBIDA_PARCIAL.value if parcial else EstadoCompra.RECIBIDA.value
        await self.session.flush()
        return await self.get_by_id(id_orden_compra)

    async def cancelar(self, id_orden_compra: int) -> OrdenCompra | None:
        result = await self.session.execute(
            select(CompraModel).where(CompraModel.id_orden_compra == id_orden_compra)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return None
        instance.estado = EstadoCompra.CANCELADA.value
        await self.session.flush()
        return await self.get_by_id(id_orden_compra)

    async def get_next_numero(self) -> str:
        result = await self.session.execute(
            select(sa_func.max(CompraModel.id_orden_compra))
        )
        max_id = result.scalar() or 0
        return f"COM-{max_id + 1:06d}"
