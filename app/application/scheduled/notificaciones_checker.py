import asyncio
import logging
from datetime import datetime, timedelta

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database.session import async_session_factory
from app.infrastructure.repositories.notificacion_model import NotificacionModel
from app.infrastructure.repositories.notificacion_repository import NotificacionRepositoryImpl
from app.application.services.notificacion_service import NotificacionService
from app.infrastructure.repositories.product_model import ProductModel
from app.infrastructure.repositories.compra_model import CompraModel
from app.infrastructure.repositories.cotizacion_model import CotizacionModel

logger = logging.getLogger(__name__)


async def _check_stock_bajo(session: AsyncSession, service: NotificacionService):
    result = await session.execute(
        select(ProductModel).where(
            ProductModel.activo == True,
            ProductModel.stock_actual <= ProductModel.stock_minimo,
        )
    )
    productos = result.scalars().all()
    for p in productos:
        existe = await session.execute(
            select(func.count(NotificacionModel.id_notificacion)).where(
                NotificacionModel.tipo == "stock_bajo",
                NotificacionModel.id_entidad == p.id_producto,
                NotificacionModel.entidad == "producto",
                NotificacionModel.leida == False,
            )
        )
        if existe.scalar() == 0:
            await service.crear_y_notificar(
                tipo="stock_bajo",
                titulo="Stock bajo",
                mensaje=f"El producto '{p.nombre}' tiene {p.stock_actual} unidades (mínimo: {p.stock_minimo})",
                entidad="producto",
                id_entidad=p.id_producto,
                rol="admin",
            )


async def _check_compras_pendientes(session: AsyncSession, service: NotificacionService):
    hace_7_dias = datetime.utcnow() - timedelta(days=7)
    result = await session.execute(
        select(CompraModel).where(
            CompraModel.estado.in_(["enviada", "recibida_parcial"]),
            CompraModel.fecha <= hace_7_dias,
        )
    )
    compras = result.scalars().all()
    for c in compras:
        existe = await session.execute(
            select(func.count(NotificacionModel.id_notificacion)).where(
                NotificacionModel.tipo == "compra_pendiente",
                NotificacionModel.id_entidad == c.id_orden_compra,
                NotificacionModel.entidad == "compra",
                NotificacionModel.leida == False,
            )
        )
        if existe.scalar() == 0:
            await service.crear_y_notificar(
                tipo="compra_pendiente",
                titulo="Compra pendiente",
                mensaje=f"La orden de compra #{c.numero_orden} lleva más de 7 días en estado '{c.estado}'",
                entidad="compra",
                id_entidad=c.id_orden_compra,
                rol="admin",
            )


async def _check_cotizaciones_vencidas(session: AsyncSession, service: NotificacionService):
    hoy = datetime.utcnow().date()
    result = await session.execute(
        select(CotizacionModel).where(
            CotizacionModel.estado == "enviada",
            CotizacionModel.fecha_vencimiento <= hoy,
        )
    )
    cotizaciones = result.scalars().all()
    for c in cotizaciones:
        existe = await session.execute(
            select(func.count(NotificacionModel.id_notificacion)).where(
                NotificacionModel.tipo == "cotizacion_vencida",
                NotificacionModel.id_entidad == c.id_cotizacion,
                NotificacionModel.entidad == "cotizacion",
                NotificacionModel.leida == False,
            )
        )
        if existe.scalar() == 0:
            await service.crear_y_notificar(
                tipo="cotizacion_vencida",
                titulo="Cotización vencida",
                mensaje=f"La cotización #{c.numero_consecutivo} venció el {c.fecha_vencimiento}",
                entidad="cotizacion",
                id_entidad=c.id_cotizacion,
                rol="admin",
            )


async def execute_checks():
    try:
        async with async_session_factory() as session:
            repo = NotificacionRepositoryImpl(session)
            service = NotificacionService(repo)
            await _check_stock_bajo(session, service)
            await _check_compras_pendientes(session, service)
            await _check_cotizaciones_vencidas(session, service)
            await session.commit()
    except Exception as e:
        logger.error(f"Notification checker error: {e}")


async def start_background_checker():
    while True:
        await execute_checks()
        await asyncio.sleep(300)
