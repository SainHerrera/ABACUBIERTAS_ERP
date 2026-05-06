from fastapi import APIRouter, Depends, HTTPException, status
from app.adapters.dependencies import get_user_repository, require_admin
from app.adapters.schemas.auth import (
    UserCreate,
    UserUpdate,
    UserResponse,
    TokenResponse,
    LoginRequest,
    RefreshRequest,
)
from app.application.services.auth_service import AuthService

router = APIRouter()


def get_auth_service(user_repo=Depends(get_user_repository)) -> AuthService:
    return AuthService(user_repo)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
async def register(body: UserCreate, auth_service: AuthService = Depends(get_auth_service)):
    try:
        user = await auth_service.register(body.email, body.password, body.nombre, body.rol.value)
        return UserResponse(
            id_usuario=user.id_usuario,
            email=user.email,
            nombre=user.nombre,
            rol=user.rol,
            activo=user.activo,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login and get tokens",
)
async def login(body: LoginRequest, auth_service: AuthService = Depends(get_auth_service)):
    try:
        tokens = await auth_service.login(body.email, body.password)
        return TokenResponse(**tokens)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access token",
)
async def refresh(body: RefreshRequest, auth_service: AuthService = Depends(get_auth_service)):
    try:
        tokens = await auth_service.refresh(body.refresh_token)
        return TokenResponse(**tokens)
    except (ValueError, Exception):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")


@router.get(
    "/users",
    response_model=list[UserResponse],
    dependencies=[Depends(require_admin)],
    summary="List all users (admin only)",
)
async def list_users(
    skip: int = 0,
    limit: int = 100,
    auth_service: AuthService = Depends(get_auth_service),
):
    users = await auth_service.get_all_users(skip, limit)
    return [
        UserResponse(
            id_usuario=u.id_usuario,
            email=u.email,
            nombre=u.nombre,
            rol=u.rol,
            activo=u.activo,
        )
        for u in users
    ]


@router.get(
    "/users/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(require_admin)],
    summary="Get user by ID (admin only)",
)
async def get_user(
    user_id: int,
    auth_service: AuthService = Depends(get_auth_service),
):
    user = await auth_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return UserResponse(
        id_usuario=user.id_usuario,
        email=user.email,
        nombre=user.nombre,
        rol=user.rol,
        activo=user.activo,
    )


@router.put(
    "/users/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(require_admin)],
    summary="Update user (admin only)",
)
async def update_user(
    user_id: int,
    body: UserUpdate,
    auth_service: AuthService = Depends(get_auth_service),
):
    try:
        update_data = body.model_dump(exclude_unset=True)
        if "password" in update_data and update_data["password"] is not None:
            pass
        elif "password" in update_data:
            del update_data["password"]

        user = await auth_service.update_user(user_id, **update_data)
        return UserResponse(
            id_usuario=user.id_usuario,
            email=user.email,
            nombre=user.nombre,
            rol=user.rol,
            activo=user.activo,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
    summary="Deactivate user (admin only)",
)
async def deactivate_user(
    user_id: int,
    auth_service: AuthService = Depends(get_auth_service),
):
    success = await auth_service.deactivate_user(user_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
