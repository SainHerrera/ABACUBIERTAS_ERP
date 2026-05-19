from abc import ABC, abstractmethod

from app.domain.entities.proveedor import Proveedor
from app.domain.value_objects.proveedor_estado import CategoriaMaterial, ProveedorEstado


class ProveedorRepository(ABC):
    @abstractmethod
    async def get_by_id(self, id_proveedor: int) -> Proveedor | None:
        pass

    @abstractmethod
    async def get_by_nit(self, nit: str) -> Proveedor | None:
        pass

    @abstractmethod
    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
        estado: ProveedorEstado | None = None,
        categoria: CategoriaMaterial | None = None,
    ) -> list[Proveedor]:
        pass

    @abstractmethod
    async def count(
        self,
        search: str | None = None,
        estado: ProveedorEstado | None = None,
        categoria: CategoriaMaterial | None = None,
    ) -> int:
        pass

    @abstractmethod
    async def create(self, proveedor: Proveedor) -> Proveedor:
        pass

    @abstractmethod
    async def update(self, proveedor: Proveedor) -> Proveedor:
        pass

    @abstractmethod
    async def delete(self, id_proveedor: int) -> bool:
        pass
