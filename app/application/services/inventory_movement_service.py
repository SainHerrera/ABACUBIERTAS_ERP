from datetime import datetime, timezone

from app.core.exceptions import NotFoundError
from app.domain.entities.inventory_movement import InventoryMovement
from app.domain.ports.movement_repository import MovementRepository
from app.domain.ports.product_repository import ProductRepository
from app.domain.value_objects.movement_type import MovementType


class InsufficientStockError(Exception):
    pass


class InvalidMovementError(Exception):
    pass


class InventoryMovementService:
    def __init__(self, product_repo: ProductRepository, movement_repo: MovementRepository):
        self.product_repo = product_repo
        self.movement_repo = movement_repo

    async def register_entry(
        self,
        product_id: int,
        quantity: int,
        user_id: int,
        reference: str | None = None,
        note: str | None = None,
    ) -> InventoryMovement:
        product = await self.product_repo.get_by_id(product_id)
        if not product or not product.activo:
            raise NotFoundError("Product not found or inactive")

        if quantity <= 0:
            raise InvalidMovementError("Quantity must be greater than zero")

        new_stock = product.stock_actual + quantity
        await self.product_repo.update_stock(product_id, new_stock)

        movement = InventoryMovement(
            id_producto=product_id,
            tipo=MovementType.IN,
            cantidad=quantity,
            referencia=reference,
            id_usuario=user_id,
            nota=note,
            fecha=datetime.now(timezone.utc),
        )
        return await self.movement_repo.create(movement)

    async def register_output(
        self,
        product_id: int,
        quantity: int,
        user_id: int,
        reference: str | None = None,
        note: str | None = None,
    ) -> InventoryMovement:
        product = await self.product_repo.get_by_id(product_id)
        if not product or not product.activo:
            raise NotFoundError("Product not found or inactive")

        if quantity <= 0:
            raise InvalidMovementError("Quantity must be greater than zero")

        if product.stock_actual < quantity:
            raise InsufficientStockError(
                f"Insufficient stock. Available: {product.stock_actual}, Requested: {quantity}"
            )

        new_stock = product.stock_actual - quantity
        await self.product_repo.update_stock(product_id, new_stock)

        movement = InventoryMovement(
            id_producto=product_id,
            tipo=MovementType.OUT,
            cantidad=quantity,
            referencia=reference,
            id_usuario=user_id,
            nota=note,
            fecha=datetime.now(timezone.utc),
        )
        return await self.movement_repo.create(movement)

    async def register_adjustment(
        self,
        product_id: int,
        quantity: int,
        user_id: int,
        reference: str | None = None,
        note: str | None = None,
    ) -> InventoryMovement:
        product = await self.product_repo.get_by_id(product_id)
        if not product or not product.activo:
            raise NotFoundError("Product not found or inactive")

        await self.product_repo.update_stock(product_id, quantity)

        movement = InventoryMovement(
            id_producto=product_id,
            tipo=MovementType.ADJUSTMENT,
            cantidad=quantity,
            referencia=reference,
            id_usuario=user_id,
            nota=note,
            fecha=datetime.now(timezone.utc),
        )
        return await self.movement_repo.create(movement)

    async def get_movement_history(
        self,
        skip: int = 0,
        limit: int = 100,
        product_id: int | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
    ):
        movements = await self.movement_repo.get_all(
            skip=skip,
            limit=limit,
            product_id=product_id,
            date_from=date_from,
            date_to=date_to,
        )
        total = await self.movement_repo.count(
            product_id=product_id,
            date_from=date_from,
            date_to=date_to,
        )
        return {
            "items": movements,
            "total": total,
            "skip": skip,
            "limit": limit,
        }
