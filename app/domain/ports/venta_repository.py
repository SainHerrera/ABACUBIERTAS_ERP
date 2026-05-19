from abc import ABC, abstractmethod

from app.domain.entities.orden_venta import OrdenVenta
from app.domain.value_objects.estado_venta import EstadoVenta


class VentaRepository(ABC):
    @abstractmethod
    async def get_by_id(self, id_orden_venta: int) -> OrdenVenta | None:
        pass

    @abstractmethod
    async def get_by_numero(self, numero_orden: str) -> OrdenVenta | None:
        pass

    @abstractmethod
    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        id_cliente: int | None = None,
        estado: EstadoVenta | None = None,
    ) -> list[OrdenVenta]:
        pass

    @abstractmethod
    async def count(
        self,
        id_cliente: int | None = None,
        estado: EstadoVenta | None = None,
    ) -> int:
        pass

    @abstractmethod
    async def get_by_cliente(self, id_cliente: int) -> list[OrdenVenta]:
        pass

    @abstractmethod
    async def get_by_cotizacion(self, id_cotizacion: int) -> OrdenVenta | None:
        pass

    @abstractmethod
    async def create(self, orden_venta: OrdenVenta) -> OrdenVenta:
        pass

    @abstractmethod
    async def update(self, orden_venta: OrdenVenta) -> OrdenVenta:
        pass

    @abstractmethod
    async def cancelar(self, id_orden_venta: int) -> OrdenVenta | None:
        pass

    @abstractmethod
    async def get_next_numero(self) -> str:
        pass
