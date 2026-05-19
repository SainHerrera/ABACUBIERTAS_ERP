from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect, status

from app.adapters.dependencies import get_db, get_current_user, require_any_authenticated
from app.adapters.schemas.notificaciones import (
    NotificacionListResponse,
    NotificacionResponse,
    NoLeidasResponse,
)
from app.application.services.notificacion_service import (
    NotificacionService,
    WebSocketManager,
    autenticar_websocket,
    manager,
)
from app.core.exceptions import NotFoundError
from app.domain.entities.user import User
from app.domain.value_objects.role import UserRole
from app.infrastructure.repositories.notificacion_repository import NotificacionRepositoryImpl

router = APIRouter()


def get_notificacion_service(db=Depends(get_db)) -> NotificacionService:
    repo = NotificacionRepositoryImpl(db)
    return NotificacionService(repo)


@router.websocket("/ws/notificaciones")
async def websocket_notificaciones(websocket: WebSocket):
    user_id = await autenticar_websocket(websocket)
    if user_id is None:
        return
    await manager.connect(user_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(user_id, websocket)
    except Exception:
        manager.disconnect(user_id, websocket)


@router.get(
    "/notificaciones",
    response_model=NotificacionListResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="List notifications for current user",
)
async def list_notificaciones(
    leida: bool | None = Query(None),
    tipo: str | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(require_any_authenticated),
    service: NotificacionService = Depends(get_notificacion_service),
):
    params = dict(skip=skip, limit=limit, tipo=tipo, leida=leida)
    if current_user.rol == UserRole.ADMIN:
        params["rol"] = UserRole.ADMIN.value
    else:
        params["id_usuario"] = current_user.id_usuario
    result = await service.listar(**params)
    return NotificacionListResponse(
        items=[NotificacionResponse.model_validate(n) for n in result["items"]],
        total=result["total"],
        skip=result["skip"],
        limit=result["limit"],
    )


@router.get(
    "/notificaciones/no-leidas",
    response_model=NoLeidasResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Count unread notifications",
)
async def count_no_leidas(
    current_user: User = Depends(require_any_authenticated),
    service: NotificacionService = Depends(get_notificacion_service),
):
    if current_user.rol == UserRole.ADMIN:
        total = await service.contar_no_leidas(rol=UserRole.ADMIN.value)
    else:
        total = await service.contar_no_leidas(id_usuario=current_user.id_usuario)
    return NoLeidasResponse(total=total)


@router.put(
    "/notificaciones/{notif_id}/leer",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_any_authenticated)],
    summary="Mark notification as read",
)
async def marcar_leida(
    notif_id: int,
    service: NotificacionService = Depends(get_notificacion_service),
):
    ok = await service.marcar_leida(notif_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")


@router.put(
    "/notificaciones/leer-todas",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_any_authenticated)],
    summary="Mark all notifications as read",
)
async def marcar_todas_leidas(
    current_user: User = Depends(require_any_authenticated),
    service: NotificacionService = Depends(get_notificacion_service),
):
    await service.marcar_todas_leidas(current_user.id_usuario)


@router.delete(
    "/notificaciones/{notif_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_any_authenticated)],
    summary="Delete a notification",
)
async def eliminar_notificacion(
    notif_id: int,
    service: NotificacionService = Depends(get_notificacion_service),
):
    ok = await service.eliminar(notif_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
