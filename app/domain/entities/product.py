from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal


@dataclass
class Product:
    id_producto: int | None = field(default=None)
    nombre: str = ""
    descripcion: str | None = None
    unidad_medida: str = "unidad"
    precio_unitario: Decimal = Decimal("0.00")
    stock_actual: int = 0
    stock_minimo: int = 0
    id_proveedor: int | None = None
    activo: bool = True
    created_at: datetime | None = field(default=None)
    updated_at: datetime | None = field(default=None)

    @property
    def stock_status(self) -> str:
        return "low" if self.stock_actual <= self.stock_minimo else "normal"

    @property
    def low_stock(self) -> bool:
        return self.stock_actual <= self.stock_minimo
