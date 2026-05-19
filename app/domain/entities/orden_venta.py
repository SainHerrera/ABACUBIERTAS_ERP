from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal

from app.domain.value_objects.estado_venta import EstadoVenta


@dataclass
class DetalleOrdenVenta:
    id_detalle_venta: int | None = field(default=None)
    id_orden_venta: int | None = None
    id_producto: int = 0
    descripcion: str | None = None
    cantidad: int = 1
    precio_unitario: Decimal = Decimal("0.00")
    descuento: Decimal = Decimal("0.00")
    subtotal: Decimal = Decimal("0.00")


@dataclass
class OrdenVenta:
    id_orden_venta: int | None = field(default=None)
    numero_orden: str | None = None
    id_cliente: int = 0
    id_cotizacion: int | None = None
    id_usuario: int = 0
    fecha_venta: datetime | None = field(default=None)
    estado: EstadoVenta = EstadoVenta.PENDIENTE
    total: Decimal = Decimal("0.00")
    observaciones: str | None = None
    created_at: datetime | None = field(default=None)
    updated_at: datetime | None = field(default=None)
    detalles: list[DetalleOrdenVenta] = field(default_factory=list)
