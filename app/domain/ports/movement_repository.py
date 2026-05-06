from abc import ABC, abstractmethod
from datetime import datetime
from app.domain.entities.inventory_movement import InventoryMovement


class MovementRepository(ABC):
    @abstractmethod
    async def get_by_id(self, id_movimiento: int) -> InventoryMovement | None:
        pass

    @abstractmethod
    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        product_id: int | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
    ) -> list[InventoryMovement]:
        pass

    @abstractmethod
    async def count(
        self,
        product_id: int | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
    ) -> int:
        pass

    @abstractmethod
    async def create(self, movement: InventoryMovement) -> InventoryMovement:
        pass

    @abstractmethod
    async def get_total_entries(self, product_id: int) -> int:
        pass

    @abstractmethod
    async def get_total_outputs(self, product_id: int) -> int:
        pass

    @abstractmethod
    async def exists_for_product(self, product_id: int) -> bool:
        pass
