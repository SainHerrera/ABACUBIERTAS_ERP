from datetime import datetime

from sqlalchemy import select, func as sa_func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.auditoria import AuditoriaLog
from app.domain.ports.auditoria_repository import AuditoriaRepository
from app.infrastructure.repositories.auditoria_model import AuditoriaLogModel


class AuditoriaRepositoryImpl(AuditoriaRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_entity(self, model: AuditoriaLogModel) -> AuditoriaLog:
        return AuditoriaLog(
            id_auditoria=model.id_auditoria,
            id_usuario=model.id_usuario,
            correo_usuario=model.correo_usuario,
            accion=model.accion,
            entidad=model.entidad,
            id_entidad=model.id_entidad,
            valor_anterior=model.valor_anterior,
            valor_nuevo=model.valor_nuevo,
            direccion_ip=model.direccion_ip,
            created_at=model.created_at,
        )

    async def create(self, log: AuditoriaLog) -> AuditoriaLog:
        model = AuditoriaLogModel(
            id_usuario=log.id_usuario,
            correo_usuario=log.correo_usuario,
            accion=log.accion,
            entidad=log.entidad,
            id_entidad=log.id_entidad,
            valor_anterior=log.valor_anterior,
            valor_nuevo=log.valor_nuevo,
            direccion_ip=log.direccion_ip,
        )
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def get_by_id(self, id_auditoria: int) -> AuditoriaLog | None:
        result = await self.session.execute(
            select(AuditoriaLogModel).where(AuditoriaLogModel.id_auditoria == id_auditoria)
        )
        instance = result.scalar_one_or_none()
        return self._to_entity(instance) if instance else None

    def _apply_filters(self, query, **filters):
        conditions = []
        if filters.get("entidad"):
            conditions.append(AuditoriaLogModel.entidad == filters["entidad"])
        if filters.get("accion"):
            conditions.append(AuditoriaLogModel.accion == filters["accion"])
        if filters.get("id_usuario"):
            conditions.append(AuditoriaLogModel.id_usuario == filters["id_usuario"])
        if filters.get("id_entidad"):
            conditions.append(AuditoriaLogModel.id_entidad == filters["id_entidad"])
        if filters.get("fecha_desde"):
            conditions.append(AuditoriaLogModel.created_at >= filters["fecha_desde"])
        if filters.get("fecha_hasta"):
            conditions.append(AuditoriaLogModel.created_at <= filters["fecha_hasta"])
        if conditions:
            query = query.where(and_(*conditions))
        return query

    async def list_logs(
        self,
        entidad: str | None = None,
        accion: str | None = None,
        id_usuario: int | None = None,
        id_entidad: int | None = None,
        fecha_desde: datetime | None = None,
        fecha_hasta: datetime | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[AuditoriaLog]:
        query = select(AuditoriaLogModel)
        query = self._apply_filters(
            query,
            entidad=entidad,
            accion=accion,
            id_usuario=id_usuario,
            id_entidad=id_entidad,
            fecha_desde=fecha_desde,
            fecha_hasta=fecha_hasta,
        )
        query = query.order_by(AuditoriaLogModel.created_at.desc())
        result = await self.session.execute(query.offset(skip).limit(limit))
        return [self._to_entity(c) for c in result.scalars().all()]

    async def count(
        self,
        entidad: str | None = None,
        accion: str | None = None,
        id_usuario: int | None = None,
        id_entidad: int | None = None,
        fecha_desde: datetime | None = None,
        fecha_hasta: datetime | None = None,
    ) -> int:
        query = select(sa_func.count(AuditoriaLogModel.id_auditoria))
        query = self._apply_filters(
            query,
            entidad=entidad,
            accion=accion,
            id_usuario=id_usuario,
            id_entidad=id_entidad,
            fecha_desde=fecha_desde,
            fecha_hasta=fecha_hasta,
        )
        result = await self.session.execute(query)
        return result.scalar()

    async def get_by_entity(self, entidad: str, id_entidad: int) -> list[AuditoriaLog]:
        result = await self.session.execute(
            select(AuditoriaLogModel)
            .where(
                AuditoriaLogModel.entidad == entidad,
                AuditoriaLogModel.id_entidad == id_entidad,
            )
            .order_by(AuditoriaLogModel.created_at.desc())
        )
        return [self._to_entity(c) for c in result.scalars().all()]
