from sqlalchemy import select, func as sa_func
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.cotizacion import Cotizacion, DetalleCotizacion
from app.domain.ports.cotizacion_repository import CotizacionRepository
from app.domain.value_objects.estado_cotizacion import EstadoCotizacion
from app.infrastructure.repositories.cotizacion_model import CotizacionModel, DetalleCotizacionModel


class CotizacionRepositoryImpl(CotizacionRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_detalle_entity(self, model: DetalleCotizacionModel) -> DetalleCotizacion:
        return DetalleCotizacion(
            id_detalle=model.id_detalle,
            id_cotizacion=model.id_cotizacion,
            id_producto=model.id_producto,
            descripcion=model.descripcion,
            cantidad=model.cantidad,
            precio_unitario=model.precio_unitario,
            descuento=model.descuento,
            subtotal=model.subtotal,
        )

    @staticmethod
    def _detalle_to_model(detalle: DetalleCotizacion) -> DetalleCotizacionModel:
        return DetalleCotizacionModel(
            id_detalle=detalle.id_detalle,
            id_cotizacion=detalle.id_cotizacion,
            id_producto=detalle.id_producto,
            descripcion=detalle.descripcion,
            cantidad=detalle.cantidad,
            precio_unitario=detalle.precio_unitario,
            descuento=detalle.descuento,
            subtotal=detalle.subtotal,
        )

    def _to_entity(self, model: CotizacionModel) -> Cotizacion:
        return Cotizacion(
            id_cotizacion=model.id_cotizacion,
            numero_consecutivo=model.numero_consecutivo,
            id_cliente=model.id_cliente,
            id_usuario=model.id_usuario,
            fecha_emision=model.fecha_emision if hasattr(model, 'fecha_emision') and model.fecha_emision else getattr(model, 'fecha', None),
            fecha_vencimiento=model.fecha_vencimiento,
            estado=EstadoCotizacion(model.estado) if model.estado else EstadoCotizacion.BORRADOR,
            subtotal=model.subtotal,
            impuestos=model.impuestos,
            descuento=model.descuento if hasattr(model, 'descuento') and model.descuento else 0,
            total=model.total,
            observaciones=model.observaciones,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    async def get_by_id(self, id_cotizacion: int) -> Cotizacion | None:
        result = await self.session.execute(
            select(CotizacionModel).where(CotizacionModel.id_cotizacion == id_cotizacion)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return None
        cotizacion = self._to_entity(instance)
        cotizacion.detalles = await self._get_detalles(id_cotizacion)
        return cotizacion

    async def get_by_numero(self, numero_consecutivo: str) -> Cotizacion | None:
        result = await self.session.execute(
            select(CotizacionModel).where(CotizacionModel.numero_consecutivo == numero_consecutivo)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return None
        cotizacion = self._to_entity(instance)
        cotizacion.detalles = await self._get_detalles(instance.id_cotizacion)
        return cotizacion

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        id_cliente: int | None = None,
        estado: EstadoCotizacion | None = None,
    ) -> list[Cotizacion]:
        query = select(CotizacionModel)

        if id_cliente is not None:
            query = query.where(CotizacionModel.id_cliente == id_cliente)
        if estado is not None:
            query = query.where(CotizacionModel.estado == estado.value)

        query = query.order_by(CotizacionModel.id_cotizacion.desc())
        result = await self.session.execute(query.offset(skip).limit(limit))
        models = result.scalars().all()

        cotizaciones = []
        for m in models:
            c = self._to_entity(m)
            c.detalles = await self._get_detalles(m.id_cotizacion)
            cotizaciones.append(c)
        return cotizaciones

    async def count(
        self,
        id_cliente: int | None = None,
        estado: EstadoCotizacion | None = None,
    ) -> int:
        query = select(sa_func.count(CotizacionModel.id_cotizacion))

        if id_cliente is not None:
            query = query.where(CotizacionModel.id_cliente == id_cliente)
        if estado is not None:
            query = query.where(CotizacionModel.estado == estado.value)

        result = await self.session.execute(query)
        return result.scalar()

    async def get_by_cliente(self, id_cliente: int) -> list[Cotizacion]:
        return await self.get_all(id_cliente=id_cliente)

    async def _get_detalles(self, id_cotizacion: int) -> list[DetalleCotizacion]:
        result = await self.session.execute(
            select(DetalleCotizacionModel).where(DetalleCotizacionModel.id_cotizacion == id_cotizacion)
        )
        return [self._to_detalle_entity(d) for d in result.scalars().all()]

    async def create(self, cotizacion: Cotizacion) -> Cotizacion:
        model = CotizacionModel(
            numero_consecutivo=cotizacion.numero_consecutivo,
            id_cliente=cotizacion.id_cliente,
            id_usuario=cotizacion.id_usuario,
            fecha_emision=cotizacion.fecha_emision,
            fecha_vencimiento=cotizacion.fecha_vencimiento,
            estado=cotizacion.estado.value,
            subtotal=cotizacion.subtotal,
            impuestos=cotizacion.impuestos,
            descuento=cotizacion.descuento,
            total=cotizacion.total,
            observaciones=cotizacion.observaciones,
        )
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)

        for detalle in cotizacion.detalles:
            detalle.id_cotizacion = model.id_cotizacion
            detalle_model = self._detalle_to_model(detalle)
            self.session.add(detalle_model)

        await self.session.flush()
        return await self.get_by_id(model.id_cotizacion)

    async def update(self, cotizacion: Cotizacion) -> Cotizacion:
        result = await self.session.execute(
            select(CotizacionModel).where(CotizacionModel.id_cotizacion == cotizacion.id_cotizacion)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            raise ValueError("Cotizacion not found")

        instance.id_cliente = cotizacion.id_cliente
        instance.id_usuario = cotizacion.id_usuario
        instance.fecha_emision = cotizacion.fecha_emision
        instance.fecha_vencimiento = cotizacion.fecha_vencimiento
        instance.estado = cotizacion.estado.value
        instance.subtotal = cotizacion.subtotal
        instance.impuestos = cotizacion.impuestos
        instance.descuento = cotizacion.descuento
        instance.total = cotizacion.total
        instance.observaciones = cotizacion.observaciones

        await self.session.flush()

        result_det = await self.session.execute(
            select(DetalleCotizacionModel).where(DetalleCotizacionModel.id_cotizacion == cotizacion.id_cotizacion)
        )
        existing_detalles = result_det.scalars().all()
        for d in existing_detalles:
            await self.session.delete(d)

        for detalle in cotizacion.detalles:
            detalle.id_cotizacion = cotizacion.id_cotizacion
            detalle_model = self._detalle_to_model(detalle)
            self.session.add(detalle_model)

        await self.session.flush()
        return await self.get_by_id(cotizacion.id_cotizacion)

    async def cambiar_estado(self, id_cotizacion: int, estado: EstadoCotizacion) -> Cotizacion | None:
        result = await self.session.execute(
            select(CotizacionModel).where(CotizacionModel.id_cotizacion == id_cotizacion)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return None
        instance.estado = estado.value
        await self.session.flush()
        return await self.get_by_id(id_cotizacion)

    async def delete(self, id_cotizacion: int) -> bool:
        result = await self.session.execute(
            select(CotizacionModel).where(CotizacionModel.id_cotizacion == id_cotizacion)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return False
        await self.session.delete(instance)
        await self.session.flush()
        return True

    async def get_next_numero(self) -> str:
        result = await self.session.execute(
            select(sa_func.max(CotizacionModel.id_cotizacion))
        )
        max_id = result.scalar() or 0
        return f"COT-{max_id + 1:06d}"
