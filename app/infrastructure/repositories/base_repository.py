from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Generic, Type, Sequence
from app.domain.ports.repository import BaseRepository
from app.infrastructure.database.base import Base

T = TypeVar("T", bound=Base)


class BaseRepositoryImpl(BaseRepository[T], Generic[T]):
    def __init__(self, session: AsyncSession, model: Type[T]):
        self.session = session
        self.model = model

    async def get_by_id(self, id: int) -> T | None:
        result = await self.session.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> Sequence[T]:
        result = await self.session.execute(
            select(self.model).offset(skip).limit(limit)
        )
        return result.scalars().all()

    async def create(self, entity: T) -> T:
        self.session.add(entity)
        await self.session.flush()
        await self.session.refresh(entity)
        return entity

    async def update(self, entity: T) -> T:
        await self.session.merge(entity)
        await self.session.flush()
        await self.session.refresh(entity)
        return entity

    async def delete(self, id: int) -> bool:
        result = await self.session.execute(
            select(self.model).where(self.model.id == id)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return False
        await self.session.delete(instance)
        await self.session.flush()
        return True
