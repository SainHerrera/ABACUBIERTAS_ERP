from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal

from app.domain.value_objects.estado_cotizacion import EstadoCotizacion


@dataclass
class DetalleCotizacion:
    id_detalle: int | None = field(default=None)
    id_cotizacion: int | None = None
    id_producto: int = 0
    descripcion: str | None = None
    cantidad: int = 1
    precio_unitario: Decimal = Decimal("0.00")
    descuento: Decimal = Decimal("0.00")
    subtotal: Decimal = Decimal("0.00")

    def calcular_subtotal(self) -> Decimal:
        total = Decimal(str(self.cantidad)) * self.precio_unitario
        descuento = total * (self.descuento / Decimal("100"))
        self.subtotal = total - descuento
        return self.subtotal


@dataclass
class Cotizacion:
    id_cotizacion: int | None = field(default=None)
    numero_consecutivo: str | None = None
    id_cliente: int = 0
    id_usuario: int = 0
    fecha_emision: datetime | None = field(default=None)
    fecha_vencimiento: datetime | None = None
    estado: EstadoCotizacion = EstadoCotizacion.BORRADOR
    subtotal: Decimal = Decimal("0.00")
    impuestos: Decimal = Decimal("0.00")
    descuento: Decimal = Decimal("0.00")
    total: Decimal = Decimal("0.00")
    observaciones: str | None = None
    created_at: datetime | None = field(default=None)
    updated_at: datetime | None = field(default=None)
    detalles: list[DetalleCotizacion] = field(default_factory=list)

    def calcular_totales(self, tasa_impuesto: Decimal = Decimal("0.19")) -> None:
        self.subtotal = sum(d.calcular_subtotal() for d in self.detalles)
        descuento_global = self.subtotal * (self.descuento / Decimal("100"))
        base_imponible = self.subtotal - descuento_global
        self.impuestos = base_imponible * tasa_impuesto
        self.total = base_imponible + self.impuestos
