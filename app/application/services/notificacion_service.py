import json
from typing import Any

from fastapi import WebSocket
from jose import JWTError

from app.core.security import decode_token
from app.domain.entities.notificacion import Notificacion
from app.domain.ports.notificacion_repository import NotificacionRepository


class WebSocketManager:
    def __init__(self):
        self._connections: dict[int, list[WebSocket]] = {}

    async def connect(self, user_id: int, websocket: WebSocket):
        await websocket.accept()
        if user_id not in self._connections:
            self._connections[user_id] = []
        self._connections[user_id].append(websocket)

    def disconnect(self, user_id: int, websocket: WebSocket):
        if user_id in self._connections:
            self._connections[user_id] = [ws for ws in self._connections[user_id] if ws != websocket]
            if not self._connections[user_id]:
                del self._connections[user_id]

    async def send_to_user(self, user_id: int, message: dict[str, Any]):
        if user_id not in self._connections:
            return
        dead = []
        for ws in self._connections[user_id]:
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(user_id, ws)

    async def broadcast(self, message: dict[str, Any]):
        dead = []
        for uid, connections in list(self._connections.items()):
            for ws in connections:
                try:
                    await ws.send_json(message)
                except Exception:
                    dead.append((uid, ws))
        for uid, ws in dead:
            self.disconnect(uid, ws)

    async def get_connected_count(self) -> int:
        return sum(len(conns) for conns in self._connections.values())


manager = WebSocketManager()


class NotificacionService:
    def __init__(self, notificacion_repo: NotificacionRepository):
        self.notificacion_repo = notificacion_repo

    async def crear_y_notificar(
        self,
        tipo: str,
        titulo: str,
        mensaje: str,
        id_usuario: int | None = None,
        rol: str | None = None,
        entidad: str | None = None,
        id_entidad: int | None = None,
    ) -> Notificacion:
        notif = Notificacion(
            id_usuario=id_usuario,
            rol=rol,
            tipo=tipo,
            titulo=titulo,
            mensaje=mensaje,
            entidad=entidad,
            id_entidad=id_entidad,
        )
        creada = await self.notificacion_repo.create(notif)
        payload = {
            "type": "notification",
            "id_notificacion": creada.id_notificacion,
            "tipo": creada.tipo,
            "titulo": creada.titulo,
            "mensaje": creada.mensaje,
            "entidad": creada.entidad,
            "id_entidad": creada.id_entidad,
            "created_at": creada.created_at.isoformat() if creada.created_at else None,
        }
        if id_usuario:
            await manager.send_to_user(id_usuario, payload)
        else:
            await manager.broadcast(payload)
        return creada

    async def listar(
        self,
        id_usuario: int | None = None,
        rol: str | None = None,
        leida: bool | None = None,
        tipo: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ):
        items = await self.notificacion_repo.list_notificaciones(
            id_usuario=id_usuario, rol=rol, leida=leida, tipo=tipo, skip=skip, limit=limit
        )
        total = await self.notificacion_repo.count(
            id_usuario=id_usuario, rol=rol, leida=leida, tipo=tipo
        )
        return {"items": items, "total": total, "skip": skip, "limit": limit}

    async def contar_no_leidas(self, id_usuario: int | None = None, rol: str | None = None) -> int:
        return await self.notificacion_repo.count(
            id_usuario=id_usuario, rol=rol, leida=False
        )

    async def marcar_leida(self, id_notificacion: int) -> bool:
        return await self.notificacion_repo.marcar_leida(id_notificacion)

    async def marcar_todas_leidas(self, id_usuario: int) -> int:
        return await self.notificacion_repo.marcar_todas_leidas(id_usuario)

    async def eliminar(self, id_notificacion: int) -> bool:
        return await self.notificacion_repo.delete(id_notificacion)


async def autenticar_websocket(websocket: WebSocket) -> int | None:
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4001)
        return None
    try:
        payload = decode_token(token)
        if payload.get("type") != "access":
            await websocket.close(code=4001)
            return None
        return int(payload["sub"])
    except (JWTError, ValueError, KeyError):
        await websocket.close(code=4001)
        return None
