from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Notificacion:
    id_notificacion: int | None = field(default=None)
    id_usuario: int | None = None
    rol: str | None = None
    tipo: str = "info"
    titulo: str = ""
    mensaje: str = ""
    entidad: str | None = None
    id_entidad: int | None = None
    leida: bool = False
    created_at: datetime | None = field(default=None)
