from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AuditLogResponse(BaseModel):
    id_auditoria: int
    id_usuario: int
    correo_usuario: str
    accion: str
    entidad: str
    id_entidad: Optional[int] = None
    valor_anterior: Optional[dict] = None
    valor_nuevo: Optional[dict] = None
    direccion_ip: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class AuditLogListResponse(BaseModel):
    items: list[AuditLogResponse]
    total: int
    skip: int
    limit: int
