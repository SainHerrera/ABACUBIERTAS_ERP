from datetime import datetime

from app.core.exceptions import NotFoundError
from app.domain.entities.auditoria import AuditoriaLog
from app.domain.ports.auditoria_repository import AuditoriaRepository


class AuditoriaService:
    def __init__(self, auditoria_repo: AuditoriaRepository):
        self.auditoria_repo = auditoria_repo

    async def log_action(
        self,
        id_usuario: int,
        correo_usuario: str,
        accion: str,
        entidad: str,
        id_entidad: int | None = None,
        valor_anterior: dict | None = None,
        valor_nuevo: dict | None = None,
        direccion_ip: str | None = None,
    ) -> AuditoriaLog:
        log = AuditoriaLog(
            id_usuario=id_usuario,
            correo_usuario=correo_usuario,
            accion=accion,
            entidad=entidad,
            id_entidad=id_entidad,
            valor_anterior=valor_anterior,
            valor_nuevo=valor_nuevo,
            direccion_ip=direccion_ip,
        )
        return await self.auditoria_repo.create(log)

    async def get_logs(
        self,
        entidad: str | None = None,
        accion: str | None = None,
        id_usuario: int | None = None,
        id_entidad: int | None = None,
        fecha_desde: datetime | None = None,
        fecha_hasta: datetime | None = None,
        skip: int = 0,
        limit: int = 100,
    ):
        items = await self.auditoria_repo.list_logs(
            entidad=entidad,
            accion=accion,
            id_usuario=id_usuario,
            id_entidad=id_entidad,
            fecha_desde=fecha_desde,
            fecha_hasta=fecha_hasta,
            skip=skip,
            limit=limit,
        )
        total = await self.auditoria_repo.count(
            entidad=entidad,
            accion=accion,
            id_usuario=id_usuario,
            id_entidad=id_entidad,
            fecha_desde=fecha_desde,
            fecha_hasta=fecha_hasta,
        )
        return {"items": items, "total": total, "skip": skip, "limit": limit}

    async def get_log_by_id(self, id_auditoria: int) -> AuditoriaLog:
        log = await self.auditoria_repo.get_by_id(id_auditoria)
        if not log:
            raise NotFoundError("Audit log not found")
        return log

    async def get_logs_by_entity(self, entidad: str, id_entidad: int) -> list[AuditoriaLog]:
        return await self.auditoria_repo.get_by_entity(entidad, id_entidad)
