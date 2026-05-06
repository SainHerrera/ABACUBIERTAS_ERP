from datetime import datetime

from sqlalchemy import func as sa_func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.inventory_movement import InventoryMovement
from app.domain.ports.movement_repository import MovementRepository
from app.domain.value_objects.movement_type import MovementType
from app.infrastructure.repositories.movement_model import MovementModel

TYPE_MAP = {
    MovementType.IN: "entrada",
    MovementType.OUT: "salida",
    MovementType.ADJUSTMENT: "ajuste",
}
TYPE_MAP_REVERSE = {v: k for k, v in TYPE_MAP.items()}


class MovementRepositoryImpl(MovementRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_entity(self, model: MovementModel) -> InventoryMovement:
        return InventoryMovement(
            id_movimiento=model.id_movimiento,
            id_producto=model.id_producto,
            tipo=TYPE_MAP_REVERSE.get(model.tipo, MovementType.IN),
            cantidad=model.cantidad,
            referencia=model.referencia,
            id_usuario=model.id_usuario,
            fecha=model.fecha,
            nota=model.nota,
        )

    async def get_by_id(self, id_movimiento: int) -> InventoryMovement | None:
        result = await self.session.execute(
            select(MovementModel).where(MovementModel.id_movimiento == id_movimiento)
        )
        instance = result.scalar_one_or_none()
        return self._to_entity(instance) if instance else None

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        product_id: int | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
    ) -> list[InventoryMovement]:
        query = select(MovementModel)
        if product_id is not None:
            query = query.where(MovementModel.id_producto == product_id)
        if date_from is not None:
            query = query.where(MovementModel.fecha >= date_from)
        if date_to is not None:
            query = query.where(MovementModel.fecha <= date_to)
        result = await self.session.execute(
            query.order_by(MovementModel.fecha.desc()).offset(skip).limit(limit)
        )
        return [self._to_entity(m) for m in result.scalars().all()]

    async def count(
        self,
        product_id: int | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
    ) -> int:
        query = select(sa_func.count(MovementModel.id_movimiento))
        if product_id is not None:
            query = query.where(MovementModel.id_producto == product_id)
        if date_from is not None:
            query = query.where(MovementModel.fecha >= date_from)
        if date_to is not None:
            query = query.where(MovementModel.fecha <= date_to)
        result = await self.session.execute(query)
        return result.scalar()

    async def create(self, movement: InventoryMovement) -> InventoryMovement:
        model = MovementModel(
            id_producto=movement.id_producto,
            tipo=TYPE_MAP[movement.tipo],
            cantidad=movement.cantidad,
            referencia=movement.referencia,
            id_usuario=movement.id_usuario,
            nota=movement.nota,
        )
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def get_total_entries(self, product_id: int) -> int:
        result = await self.session.execute(
            select(sa_func.coalesce(sa_func.sum(MovementModel.cantidad), 0)).where(
                MovementModel.id_producto == product_id,
                MovementModel.tipo == "entrada",
            )
        )
        return result.scalar()

    async def get_total_outputs(self, product_id: int) -> int:
        result = await self.session.execute(
            select(sa_func.coalesce(sa_func.sum(MovementModel.cantidad), 0)).where(
                MovementModel.id_producto == product_id,
                MovementModel.tipo == "salida",
            )
        )
        return result.scalar()

    async def exists_for_product(self, product_id: int) -> bool:
        result = await self.session.execute(
            select(MovementModel.id_movimiento).where(
                MovementModel.id_producto == product_id
            ).limit(1)
        )
        return result.scalar_one_or_none() is not None
