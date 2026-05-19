from abc import ABC, abstractmethod

from app.domain.entities.orden_compra import OrdenCompra
from app.domain.value_objects.estado_compra import EstadoCompra


class CompraRepository(ABC):
    @abstractmethod
    async def get_by_id(self, id_orden_compra: int) -> OrdenCompra | None:
        pass

    @abstractmethod
    async def get_by_numero(self, numero_orden: str) -> OrdenCompra | None:
        pass

    @abstractmethod
    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        id_proveedor: int | None = None,
        estado: EstadoCompra | None = None,
    ) -> list[OrdenCompra]:
        pass

    @abstractmethod
    async def count(
        self,
        id_proveedor: int | None = None,
        estado: EstadoCompra | None = None,
    ) -> int:
        pass

    @abstractmethod
    async def create(self, orden: OrdenCompra) -> OrdenCompra:
        pass

    @abstractmethod
    async def update(self, orden: OrdenCompra) -> OrdenCompra:
        pass

    @abstractmethod
    async def recibir_orden(self, id_orden_compra: int, parcial: bool = False) -> OrdenCompra | None:
        pass

    @abstractmethod
    async def cancelar(self, id_orden_compra: int) -> OrdenCompra | None:
        pass

    @abstractmethod
    async def get_next_numero(self) -> str:
        pass
