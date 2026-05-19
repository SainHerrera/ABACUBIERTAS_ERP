from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class AuditoriaLog:
    id_auditoria: int | None = field(default=None)
    id_usuario: int = 0
    correo_usuario: str = ""
    accion: str = ""
    entidad: str = ""
    id_entidad: int | None = None
    valor_anterior: dict | None = field(default=None)
    valor_nuevo: dict | None = field(default=None)
    direccion_ip: str | None = None
    created_at: datetime | None = field(default=None)
