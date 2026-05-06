from datetime import datetime, timezone
from app.domain.entities.user import User
from app.domain.ports.user_repository import UserRepository
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
)


class AuthService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def register(self, email: str, password: str, nombre: str, rol: str = "ventas") -> User:
        existing = await self.user_repo.get_by_email(email)
        if existing:
            raise ValueError("Email already registered")

        user = User(
            email=email,
            password_hash=hash_password(password),
            nombre=nombre,
            rol=rol,
            activo=True,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        return await self.user_repo.create(user)

    async def login(self, email: str, password: str) -> dict[str, str]:
        user = await self.user_repo.get_by_email(email)
        if not user or not verify_password(password, user.password_hash):
            raise ValueError("Invalid credentials")
        if not user.activo:
            raise ValueError("Account is deactivated")

        return {
            "access_token": create_access_token(user.id_usuario, {"rol": user.rol}),
            "refresh_token": create_refresh_token(user.id_usuario),
            "token_type": "bearer",
        }

    async def refresh(self, refresh_token: str) -> dict[str, str]:
        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise ValueError("Invalid token type")

        user_id = int(payload["sub"])
        user = await self.user_repo.get_by_id(user_id)
        if not user or not user.activo:
            raise ValueError("Invalid or inactive user")

        return {
            "access_token": create_access_token(user.id_usuario, {"rol": user.rol}),
            "refresh_token": create_refresh_token(user.id_usuario),
            "token_type": "bearer",
        }

    async def get_user_by_id(self, id_usuario: int) -> User | None:
        return await self.user_repo.get_by_id(id_usuario)

    async def get_all_users(self, skip: int = 0, limit: int = 100) -> list[User]:
        return await self.user_repo.get_all(skip, limit)

    async def update_user(self, id_usuario: int, **kwargs) -> User:
        user = await self.user_repo.get_by_id(id_usuario)
        if not user:
            raise ValueError("User not found")

        for key, value in kwargs.items():
            if key == "password":
                setattr(user, "password_hash", hash_password(value))
            elif hasattr(user, key):
                setattr(user, key, value)

        user.updated_at = datetime.now(timezone.utc)
        return await self.user_repo.update(user)

    async def deactivate_user(self, id_usuario: int) -> bool:
        return await self.user_repo.deactivate(id_usuario)
