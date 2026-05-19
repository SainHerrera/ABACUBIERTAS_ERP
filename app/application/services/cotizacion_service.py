from datetime import datetime, timedelta
from decimal import Decimal

from app.core.exceptions import ConflictError, NotFoundError
from app.domain.entities.cotizacion import Cotizacion, DetalleCotizacion
from app.domain.ports.cotizacion_repository import CotizacionRepository
from app.domain.value_objects.estado_cotizacion import EstadoCotizacion

TASA_IMPUESTO = Decimal("0.19")
ESTADOS_SIGUIENTES: dict[EstadoCotizacion, list[EstadoCotizacion]] = {
    EstadoCotizacion.BORRADOR: [EstadoCotizacion.ENVIADA],
    EstadoCotizacion.ENVIADA: [EstadoCotizacion.APROBADA, EstadoCotizacion.RECHAZADA],
    EstadoCotizacion.APROBADA: [],
    EstadoCotizacion.RECHAZADA: [],
    EstadoCotizacion.VENCIDA: [],
}


class CotizacionService:
    def __init__(self, cotizacion_repo: CotizacionRepository):
        self.cotizacion_repo = cotizacion_repo

    async def create_cotizacion(
        self,
        id_cliente: int,
        id_usuario: int,
        detalles_data: list[dict],
        fecha_vencimiento: datetime | None = None,
        descuento: Decimal = Decimal("0.00"),
        observaciones: str | None = None,
    ) -> Cotizacion:
        numero = await self.cotizacion_repo.get_next_numero()

        detalles = []
        for d in detalles_data:
            detalle = DetalleCotizacion(
                id_producto=d["id_producto"],
                descripcion=d.get("descripcion"),
                cantidad=d.get("cantidad", 1),
                precio_unitario=Decimal(str(d["precio_unitario"])),
                descuento=Decimal(str(d.get("descuento", 0))),
            )
            detalle.calcular_subtotal()
            detalles.append(detalle)

        cotizacion = Cotizacion(
            numero_consecutivo=numero,
            id_cliente=id_cliente,
            id_usuario=id_usuario,
            fecha_emision=datetime.utcnow(),
            fecha_vencimiento=fecha_vencimiento or (datetime.utcnow() + timedelta(days=30)),
            estado=EstadoCotizacion.BORRADOR,
            descuento=Decimal(str(descuento)),
            observaciones=observaciones,
            detalles=detalles,
        )
        cotizacion.calcular_totales(tasa_impuesto=TASA_IMPUESTO)
        return await self.cotizacion_repo.create(cotizacion)

    async def get_cotizaciones(
        self,
        skip: int = 0,
        limit: int = 100,
        id_cliente: int | None = None,
        estado: EstadoCotizacion | None = None,
    ):
        items = await self.cotizacion_repo.get_all(
            skip=skip, limit=limit, id_cliente=id_cliente, estado=estado
        )
        total = await self.cotizacion_repo.count(id_cliente=id_cliente, estado=estado)
        return {"items": items, "total": total, "skip": skip, "limit": limit}

    async def get_cotizacion(self, id_cotizacion: int) -> Cotizacion:
        cotizacion = await self.cotizacion_repo.get_by_id(id_cotizacion)
        if not cotizacion:
            raise NotFoundError("Cotizacion not found")
        return cotizacion

    async def update_cotizacion(
        self,
        id_cotizacion: int,
        id_cliente: int | None = None,
        id_usuario: int | None = None,
        fecha_vencimiento: datetime | None = None,
        descuento: Decimal | None = None,
        observaciones: str | None = None,
        detalles_data: list[dict] | None = None,
    ) -> Cotizacion:
        cotizacion = await self.cotizacion_repo.get_by_id(id_cotizacion)
        if not cotizacion:
            raise NotFoundError("Cotizacion not found")

        if cotizacion.estado != EstadoCotizacion.BORRADOR:
            raise ValueError("Only borrador cotizaciones can be edited")

        if id_cliente is not None:
            cotizacion.id_cliente = id_cliente
        if id_usuario is not None:
            cotizacion.id_usuario = id_usuario
        if fecha_vencimiento is not None:
            cotizacion.fecha_vencimiento = fecha_vencimiento
        if descuento is not None:
            cotizacion.descuento = Decimal(str(descuento))
        if observaciones is not None:
            cotizacion.observaciones = observaciones

        if detalles_data is not None:
            nuevos_detalles = []
            for d in detalles_data:
                detalle = DetalleCotizacion(
                    id_producto=d["id_producto"],
                    descripcion=d.get("descripcion"),
                    cantidad=d.get("cantidad", 1),
                    precio_unitario=Decimal(str(d["precio_unitario"])),
                    descuento=Decimal(str(d.get("descuento", 0))),
                )
                detalle.calcular_subtotal()
                nuevos_detalles.append(detalle)
            cotizacion.detalles = nuevos_detalles

        cotizacion.calcular_totales(tasa_impuesto=TASA_IMPUESTO)
        return await self.cotizacion_repo.update(cotizacion)

    async def cambiar_estado(
        self, id_cotizacion: int, nuevo_estado: EstadoCotizacion
    ) -> Cotizacion:
        cotizacion = await self.cotizacion_repo.get_by_id(id_cotizacion)
        if not cotizacion:
            raise NotFoundError("Cotizacion not found")

        permitidos = ESTADOS_SIGUIENTES.get(cotizacion.estado, [])
        if nuevo_estado not in permitidos and cotizacion.estado != nuevo_estado:
            raise ValueError(
                f"Cannot transition from {cotizacion.estado.value} to {nuevo_estado.value}. "
                f"Allowed: {[e.value for e in permitidos]}"
            )

        resultado = await self.cotizacion_repo.cambiar_estado(id_cotizacion, nuevo_estado)
        if resultado is None:
            raise NotFoundError("Cotizacion not found")
        return resultado

    async def delete_cotizacion(self, id_cotizacion: int) -> bool:
        cotizacion = await self.cotizacion_repo.get_by_id(id_cotizacion)
        if not cotizacion:
            raise NotFoundError("Cotizacion not found")

        if cotizacion.estado == EstadoCotizacion.APROBADA:
            raise ConflictError("Cannot delete an approved cotizacion")

        return await self.cotizacion_repo.delete(id_cotizacion)
