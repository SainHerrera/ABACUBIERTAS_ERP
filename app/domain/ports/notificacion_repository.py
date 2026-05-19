from abc import ABC, abstractmethod

from app.domain.entities.notificacion import Notificacion


class NotificacionRepository(ABC):
    @abstractmethod
    async def create(self, notificacion: Notificacion) -> Notificacion:
        pass

    @abstractmethod
    async def get_by_id(self, id_notificacion: int) -> Notificacion | None:
        pass

    @abstractmethod
    async def list_notificaciones(
        self,
        id_usuario: int | None = None,
        rol: str | None = None,
        leida: bool | None = None,
        tipo: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Notificacion]:
        pass

    @abstractmethod
    async def count(
        self,
        id_usuario: int | None = None,
        rol: str | None = None,
        leida: bool | None = None,
        tipo: str | None = None,
    ) -> int:
        pass

    @abstractmethod
    async def marcar_leida(self, id_notificacion: int) -> bool:
        pass

    @abstractmethod
    async def marcar_todas_leidas(self, id_usuario: int) -> int:
        pass

    @abstractmethod
    async def delete(self, id_notificacion: int) -> bool:
        pass

    @abstractmethod
    async def get_no_leidas(self, id_usuario: int | None = None, rol: str | None = None) -> list[Notificacion]:
        pass
