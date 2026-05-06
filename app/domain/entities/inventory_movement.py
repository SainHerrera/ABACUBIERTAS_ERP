from dataclasses import dataclass, field
from datetime import datetime
from app.domain.value_objects.movement_type import MovementType


@dataclass
class InventoryMovement:
    id_movimiento: int | None = field(default=None)
    id_producto: int = 0
    tipo: MovementType = MovementType.IN
    cantidad: int = 0
    referencia: str | None = None
    id_usuario: int = 0
    fecha: datetime | None = field(default=None)
    nota: str | None = None
