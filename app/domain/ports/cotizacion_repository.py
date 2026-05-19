from abc import ABC, abstractmethod

from app.domain.entities.cotizacion import Cotizacion
from app.domain.value_objects.estado_cotizacion import EstadoCotizacion


class CotizacionRepository(ABC):
    @abstractmethod
    async def get_by_id(self, id_cotizacion: int) -> Cotizacion | None:
        pass

    @abstractmethod
    async def get_by_numero(self, numero_consecutivo: str) -> Cotizacion | None:
        pass

    @abstractmethod
    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        id_cliente: int | None = None,
        estado: EstadoCotizacion | None = None,
    ) -> list[Cotizacion]:
        pass

    @abstractmethod
    async def count(
        self,
        id_cliente: int | None = None,
        estado: EstadoCotizacion | None = None,
    ) -> int:
        pass

    @abstractmethod
    async def get_by_cliente(self, id_cliente: int) -> list[Cotizacion]:
        pass

    @abstractmethod
    async def create(self, cotizacion: Cotizacion) -> Cotizacion:
        pass

    @abstractmethod
    async def update(self, cotizacion: Cotizacion) -> Cotizacion:
        pass

    @abstractmethod
    async def cambiar_estado(self, id_cotizacion: int, estado: EstadoCotizacion) -> Cotizacion | None:
        pass

    @abstractmethod
    async def delete(self, id_cotizacion: int) -> bool:
        pass

    @abstractmethod
    async def get_next_numero(self) -> str:
        pass
