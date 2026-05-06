from abc import ABC, abstractmethod
from app.domain.entities.product import Product


class ProductRepository(ABC):
    @abstractmethod
    async def get_by_id(self, id_producto: int) -> Product | None:
        pass

    @abstractmethod
    async def get_by_name(self, nombre: str) -> Product | None:
        pass

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100, search: str | None = None) -> list[Product]:
        pass

    @abstractmethod
    async def count(self, search: str | None = None) -> int:
        pass

    @abstractmethod
    async def create(self, product: Product) -> Product:
        pass

    @abstractmethod
    async def update(self, product: Product) -> Product:
        pass

    @abstractmethod
    async def soft_delete(self, id_producto: int) -> bool:
        pass

    @abstractmethod
    async def hard_delete(self, id_producto: int) -> bool:
        pass

    @abstractmethod
    async def get_low_stock(self) -> list[Product]:
        pass

    @abstractmethod
    async def update_stock(self, id_producto: int, new_stock: int) -> bool:
        pass
