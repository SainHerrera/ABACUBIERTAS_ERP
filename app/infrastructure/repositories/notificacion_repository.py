from sqlalchemy import select, func as sa_func, and_, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.notificacion import Notificacion
from app.domain.ports.notificacion_repository import NotificacionRepository
from app.infrastructure.repositories.notificacion_model import NotificacionModel


class NotificacionRepositoryImpl(NotificacionRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_entity(self, model: NotificacionModel) -> Notificacion:
        return Notificacion(
            id_notificacion=model.id_notificacion,
            id_usuario=model.id_usuario,
            rol=model.rol,
            tipo=model.tipo,
            titulo=model.titulo,
            mensaje=model.mensaje,
            entidad=model.entidad,
            id_entidad=model.id_entidad,
            leida=model.leida,
            created_at=model.created_at,
        )

    async def create(self, notificacion: Notificacion) -> Notificacion:
        model = NotificacionModel(
            id_usuario=notificacion.id_usuario,
            rol=notificacion.rol,
            tipo=notificacion.tipo,
            titulo=notificacion.titulo,
            mensaje=notificacion.mensaje,
            entidad=notificacion.entidad,
            id_entidad=notificacion.id_entidad,
            leida=notificacion.leida,
        )
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def get_by_id(self, id_notificacion: int) -> Notificacion | None:
        result = await self.session.execute(
            select(NotificacionModel).where(NotificacionModel.id_notificacion == id_notificacion)
        )
        instance = result.scalar_one_or_none()
        return self._to_entity(instance) if instance else None

    def _apply_filters(self, query, **filters):
        conditions = []
        if filters.get("id_usuario") is not None:
            conditions.append(NotificacionModel.id_usuario == filters["id_usuario"])
        if filters.get("rol"):
            conditions.append(NotificacionModel.rol == filters["rol"])
        if filters.get("leida") is not None:
            conditions.append(NotificacionModel.leida == filters["leida"])
        if filters.get("tipo"):
            conditions.append(NotificacionModel.tipo == filters["tipo"])
        if conditions:
            query = query.where(and_(*conditions))
        return query

    async def list_notificaciones(
        self,
        id_usuario: int | None = None,
        rol: str | None = None,
        leida: bool | None = None,
        tipo: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Notificacion]:
        query = select(NotificacionModel)
        query = self._apply_filters(query, id_usuario=id_usuario, rol=rol, leida=leida, tipo=tipo)
        query = query.order_by(NotificacionModel.created_at.desc())
        result = await self.session.execute(query.offset(skip).limit(limit))
        return [self._to_entity(c) for c in result.scalars().all()]

    async def count(
        self,
        id_usuario: int | None = None,
        rol: str | None = None,
        leida: bool | None = None,
        tipo: str | None = None,
    ) -> int:
        query = select(sa_func.count(NotificacionModel.id_notificacion))
        query = self._apply_filters(query, id_usuario=id_usuario, rol=rol, leida=leida, tipo=tipo)
        result = await self.session.execute(query)
        return result.scalar()

    async def marcar_leida(self, id_notificacion: int) -> bool:
        result = await self.session.execute(
            select(NotificacionModel).where(NotificacionModel.id_notificacion == id_notificacion)
        )
        instance = result.scalar_one_or_none()
        if not instance:
            return False
        instance.leida = True
        await self.session.flush()
        return True

    async def marcar_todas_leidas(self, id_usuario: int) -> int:
        result = await self.session.execute(
            select(NotificacionModel).where(
                NotificacionModel.id_usuario == id_usuario,
                NotificacionModel.leida == False,
            )
        )
        instances = result.scalars().all()
        for inst in instances:
            inst.leida = True
        await self.session.flush()
        return len(instances)

    async def delete(self, id_notificacion: int) -> bool:
        result = await self.session.execute(
            select(NotificacionModel).where(NotificacionModel.id_notificacion == id_notificacion)
        )
        instance = result.scalar_one_or_none()
        if not instance:
            return False
        await self.session.delete(instance)
        await self.session.flush()
        return True

    async def get_no_leidas(self, id_usuario: int | None = None, rol: str | None = None) -> list[Notificacion]:
        conditions = [NotificacionModel.leida == False]
        if id_usuario is not None and rol is not None:
            conditions.append(
                (NotificacionModel.id_usuario == id_usuario) | (NotificacionModel.rol == rol)
            )
        elif id_usuario is not None:
            conditions.append(NotificacionModel.id_usuario == id_usuario)
        elif rol is not None:
            conditions.append(NotificacionModel.rol == rol)
        result = await self.session.execute(
            select(NotificacionModel).where(and_(*conditions)).order_by(NotificacionModel.created_at.desc())
        )
        return [self._to_entity(c) for c in result.scalars().all()]
