from abc import ABC, abstractmethod
from datetime import datetime

from app.domain.entities.auditoria import AuditoriaLog


class AuditoriaRepository(ABC):
    @abstractmethod
    async def create(self, log: AuditoriaLog) -> AuditoriaLog:
        pass

    @abstractmethod
    async def get_by_id(self, id_auditoria: int) -> AuditoriaLog | None:
        pass

    @abstractmethod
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
        pass

    @abstractmethod
    async def count(
        self,
        entidad: str | None = None,
        accion: str | None = None,
        id_usuario: int | None = None,
        id_entidad: int | None = None,
        fecha_desde: datetime | None = None,
        fecha_hasta: datetime | None = None,
    ) -> int:
        pass

    @abstractmethod
    async def get_by_entity(self, entidad: str, id_entidad: int) -> list[AuditoriaLog]:
        pass
