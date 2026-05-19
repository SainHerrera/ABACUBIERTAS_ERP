from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal

from app.domain.value_objects.estado_compra import EstadoCompra


@dataclass
class DetalleOrdenCompra:
    id_detalle_compra: int | None = field(default=None)
    id_orden_compra: int | None = None
    id_producto: int = 0
    descripcion: str | None = None
    cantidad: int = 1
    costo_unitario: Decimal = Decimal("0.00")
    descuento: Decimal = Decimal("0.00")
    subtotal: Decimal = Decimal("0.00")


@dataclass
class OrdenCompra:
    id_orden_compra: int | None = field(default=None)
    numero_orden: str | None = None
    id_proveedor: int = 0
    id_usuario: int = 0
    fecha: datetime | None = field(default=None)
    estado: EstadoCompra = EstadoCompra.BORRADOR
    total: Decimal = Decimal("0.00")
    observaciones: str | None = None
    created_at: datetime | None = field(default=None)
    updated_at: datetime | None = field(default=None)
    detalles: list[DetalleOrdenCompra] = field(default_factory=list)
