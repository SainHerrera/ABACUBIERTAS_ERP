from abc import ABC, abstractmethod

from app.domain.entities.cliente import Cliente
from app.domain.value_objects.cliente_estado import ClienteEstado, TipoCliente


class ClienteRepository(ABC):
    @abstractmethod
    async def get_by_id(self, id_cliente: int) -> Cliente | None:
        pass

    @abstractmethod
    async def get_by_nit(self, nit_cc: str) -> Cliente | None:
        pass

    @abstractmethod
    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
        estado: ClienteEstado | None = None,
        tipo: TipoCliente | None = None,
    ) -> list[Cliente]:
        pass

    @abstractmethod
    async def count(
        self,
        search: str | None = None,
        estado: ClienteEstado | None = None,
        tipo: TipoCliente | None = None,
    ) -> int:
        pass

    @abstractmethod
    async def create(self, cliente: Cliente) -> Cliente:
        pass

    @abstractmethod
    async def update(self, cliente: Cliente) -> Cliente:
        pass

    @abstractmethod
    async def delete(self, id_cliente: int) -> bool:
        pass
