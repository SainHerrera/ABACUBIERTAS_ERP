from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.entities.user import User
from app.domain.ports.user_repository import UserRepository
from app.domain.value_objects.role import UserRole
from app.infrastructure.repositories.user_model import UserModel


SQL_TO_ROLE = {
    "gerencia": UserRole.ADMIN,
    "ventas": UserRole.SALES,
    "compras": UserRole.INVENTORY,
    "bodega": UserRole.INVENTORY,
    "admin": UserRole.ADMIN,
}

ROLE_TO_SQL = {
    UserRole.ADMIN: "admin",
    UserRole.SALES: "ventas",
    UserRole.INVENTORY: "compras",
}


class UserRepositoryImpl(UserRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_entity(self, model: UserModel) -> User:
        return User(
            id_usuario=model.id_usuario,
            nombre=model.nombre,
            email=model.email,
            password_hash=model.password_hash,
            rol=SQL_TO_ROLE.get(model.rol, UserRole.SALES),
            activo=model.activo,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    async def get_by_id(self, id_usuario: int) -> User | None:
        result = await self.session.execute(select(UserModel).where(UserModel.id_usuario == id_usuario))
        instance = result.scalar_one_or_none()
        return self._to_entity(instance) if instance else None

    async def get_by_email(self, email: str) -> User | None:
        result = await self.session.execute(select(UserModel).where(UserModel.email == email))
        instance = result.scalar_one_or_none()
        return self._to_entity(instance) if instance else None

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[User]:
        result = await self.session.execute(select(UserModel).offset(skip).limit(limit))
        return [self._to_entity(u) for u in result.scalars().all()]

    async def create(self, user: User) -> User:
        model = UserModel(
            nombre=user.nombre,
            email=user.email,
            password_hash=user.password_hash,
            rol=ROLE_TO_SQL[user.rol],
            activo=user.activo,
        )
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def update(self, user: User) -> User:
        model = UserModel(
            id_usuario=user.id_usuario,
            nombre=user.nombre,
            email=user.email,
            password_hash=user.password_hash,
            rol=ROLE_TO_SQL[user.rol],
            activo=user.activo,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )
        await self.session.merge(model)
        await self.session.flush()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def deactivate(self, id_usuario: int) -> bool:
        result = await self.session.execute(select(UserModel).where(UserModel.id_usuario == id_usuario))
        instance = result.scalar_one_or_none()
        if instance is None:
            return False
        instance.activo = False
        await self.session.flush()
        return True
