from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field

from app.domain.entities.orden_venta import OrdenVenta, DetalleOrdenVenta
from app.domain.value_objects.estado_venta import EstadoVenta


class DetalleVentaSchema(BaseModel):
    id_producto: int
    descripcion: Optional[str] = None
    cantidad: int = Field(default=1, ge=1)
    precio_unitario: Decimal = Field(..., decimal_places=2)
    descuento: Decimal = Field(default=Decimal("0.00"), decimal_places=2)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id_producto": 1,
                    "descripcion": "Tornillo galvanizado 1/2",
                    "cantidad": 10,
                    "precio_unitario": 500.00,
                    "descuento": 0.00,
                }
            ]
        }
    }


class DetalleVentaResponse(BaseModel):
    id_detalle_venta: int
    id_orden_venta: int
    id_producto: int
    descripcion: Optional[str] = None
    cantidad: int
    precio_unitario: Decimal
    descuento: Decimal
    subtotal: Decimal

    class Config:
        from_attributes = True


class VentaCreate(BaseModel):
    id_cliente: int
    observaciones: Optional[str] = None
    detalles: list[DetalleVentaSchema] = Field(..., min_length=1)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id_cliente": 1,
                    "observaciones": "Venta de contado",
                    "detalles": [
                        {
                            "id_producto": 1,
                            "descripcion": "Tornillo galvanizado 1/2",
                            "cantidad": 10,
                            "precio_unitario": 500.00,
                            "descuento": 0.00,
                        },
                        {
                            "id_producto": 2,
                            "descripcion": "Martillo de carpintero",
                            "cantidad": 2,
                            "precio_unitario": 15000.00,
                            "descuento": 1000.00,
                        },
                    ],
                }
            ]
        }
    }


class VentaConvertQuote(BaseModel):
    observaciones: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "observaciones": "Convertida desde cotización #1",
                }
            ]
        }
    }


class VentaUpdate(BaseModel):
    observaciones: Optional[str] = None
    estado: Optional[EstadoVenta] = None


class VentaResponse(BaseModel):
    id_orden_venta: int
    numero_orden: Optional[str] = None
    id_cliente: int
    id_cotizacion: Optional[int] = None
    id_usuario: int
    fecha_venta: Optional[datetime] = None
    estado: EstadoVenta
    total: Decimal
    observaciones: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    detalles: list[DetalleVentaResponse] = []

    class Config:
        from_attributes = True


class VentaListResponse(BaseModel):
    items: list[VentaResponse]
    total: int
    skip: int
    limit: int


def detalle_venta_to_response(detalle: DetalleOrdenVenta) -> DetalleVentaResponse:
    return DetalleVentaResponse(
        id_detalle_venta=detalle.id_detalle_venta or 0,
        id_orden_venta=detalle.id_orden_venta or 0,
        id_producto=detalle.id_producto,
        descripcion=detalle.descripcion,
        cantidad=detalle.cantidad,
        precio_unitario=detalle.precio_unitario,
        descuento=detalle.descuento,
        subtotal=detalle.subtotal,
    )


def venta_to_response(venta: OrdenVenta) -> VentaResponse:
    return VentaResponse(
        id_orden_venta=venta.id_orden_venta or 0,
        numero_orden=venta.numero_orden,
        id_cliente=venta.id_cliente,
        id_cotizacion=venta.id_cotizacion,
        id_usuario=venta.id_usuario,
        fecha_venta=venta.fecha_venta,
        estado=venta.estado,
        total=venta.total,
        observaciones=venta.observaciones,
        created_at=venta.created_at,
        updated_at=venta.updated_at,
        detalles=[detalle_venta_to_response(d) for d in venta.detalles],
    )
