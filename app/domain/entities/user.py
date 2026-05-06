from dataclasses import dataclass, field
from datetime import datetime
from app.domain.value_objects.role import UserRole


@dataclass
class User:
    id_usuario: int | None = field(default=None)
    nombre: str = ""
    email: str = ""
    password_hash: str = ""
    rol: UserRole = UserRole.SALES
    activo: bool = True
    created_at: datetime | None = field(default=None)
    updated_at: datetime | None = field(default=None)
