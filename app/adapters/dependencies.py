from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError
from app.core.security import decode_token
from app.domain.entities.user import User
from app.domain.ports.user_repository import UserRepository
from app.domain.value_objects.role import UserRole
from app.infrastructure.database.session import get_db
from app.infrastructure.repositories.user_repository import UserRepositoryImpl

security = HTTPBearer()


def get_user_repository(db=Depends(get_db)) -> UserRepository:
    return UserRepositoryImpl(db)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    user_repo: UserRepository = Depends(get_user_repository),
) -> User:
    try:
        payload = decode_token(credentials.credentials)
        if payload.get("type") != "access":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")
        user_id = int(payload["sub"])
    except (JWTError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    user = await user_repo.get_by_id(user_id)
    if not user or not user.activo:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive")
    return user


def require_role(*roles: UserRole):
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.rol not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        return current_user
    return role_checker


def require_admin(current_user: User = Depends(require_role(UserRole.ADMIN))) -> User:
    return current_user


WAREHOUSE_ROLES = {UserRole.ADMIN, UserRole.INVENTORY}


def require_warehouse(current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.INVENTORY))) -> User:
    return current_user


def require_any_authenticated(current_user: User = Depends(get_current_user)) -> User:
    return current_user
