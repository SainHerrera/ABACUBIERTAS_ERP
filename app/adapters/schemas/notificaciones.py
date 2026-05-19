from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class NotificacionResponse(BaseModel):
    id_notificacion: int
    id_usuario: Optional[int] = None
    rol: Optional[str] = None
    tipo: str
    titulo: str
    mensaje: str
    entidad: Optional[str] = None
    id_entidad: Optional[int] = None
    leida: bool = False
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class NotificacionListResponse(BaseModel):
    items: list[NotificacionResponse]
    total: int
    skip: int
    limit: int


class NoLeidasResponse(BaseModel):
    total: int
