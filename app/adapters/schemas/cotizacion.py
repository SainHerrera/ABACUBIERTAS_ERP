from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field

from app.domain.entities.cotizacion import Cotizacion, DetalleCotizacion
from app.domain.value_objects.estado_cotizacion import EstadoCotizacion


class DetalleCotizacionSchema(BaseModel):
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
                    "cantidad": 50,
                    "precio_unitario": 500.00,
                    "descuento": 0.00,
                }
            ]
        }
    }


class DetalleCotizacionResponse(BaseModel):
    id_detalle: int
    id_cotizacion: int
    id_producto: int
    descripcion: Optional[str] = None
    cantidad: int
    precio_unitario: Decimal
    descuento: Decimal
    subtotal: Decimal

    class Config:
        from_attributes = True


class CotizacionCreate(BaseModel):
    id_cliente: int
    fecha_vencimiento: Optional[datetime] = None
    descuento: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    observaciones: Optional[str] = None
    detalles: list[DetalleCotizacionSchema] = Field(..., min_length=1)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id_cliente": 1,
                    "fecha_vencimiento": "2026-06-18T00:00:00",
                    "descuento": 0.00,
                    "observaciones": "Cotización de prueba",
                    "detalles": [
                        {
                            "id_producto": 1,
                            "descripcion": "Tornillo galvanizado 1/2",
                            "cantidad": 50,
                            "precio_unitario": 500.00,
                            "descuento": 0.00,
                        },
                        {
                            "id_producto": 2,
                            "descripcion": "Martillo de carpintero",
                            "cantidad": 10,
                            "precio_unitario": 15000.00,
                            "descuento": 0.00,
                        },
                    ],
                }
            ]
        }
    }


class CotizacionUpdate(BaseModel):
    id_cliente: Optional[int] = None
    fecha_vencimiento: Optional[datetime] = None
    descuento: Optional[Decimal] = Field(None, decimal_places=2)
    observaciones: Optional[str] = None
    detalles: Optional[list[DetalleCotizacionSchema]] = None


class CotizacionEstadoUpdate(BaseModel):
    estado: EstadoCotizacion

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "estado": "aprobada",
                }
            ]
        }
    }


class CotizacionResponse(BaseModel):
    id_cotizacion: int
    numero_consecutivo: Optional[str] = None
    id_cliente: int
    id_usuario: int
    fecha_emision: Optional[datetime] = None
    fecha_vencimiento: Optional[datetime] = None
    estado: EstadoCotizacion
    subtotal: Decimal
    impuestos: Decimal
    descuento: Decimal
    total: Decimal
    observaciones: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    detalles: list[DetalleCotizacionResponse] = []

    class Config:
        from_attributes = True


class CotizacionListResponse(BaseModel):
    items: list[CotizacionResponse]
    total: int
    skip: int
    limit: int


def detalle_to_response(detalle: DetalleCotizacion) -> DetalleCotizacionResponse:
    return DetalleCotizacionResponse(
        id_detalle=detalle.id_detalle or 0,
        id_cotizacion=detalle.id_cotizacion or 0,
        id_producto=detalle.id_producto,
        descripcion=detalle.descripcion,
        cantidad=detalle.cantidad,
        precio_unitario=detalle.precio_unitario,
        descuento=detalle.descuento,
        subtotal=detalle.subtotal,
    )


def cotizacion_to_response(cotizacion: Cotizacion) -> CotizacionResponse:
    return CotizacionResponse(
        id_cotizacion=cotizacion.id_cotizacion or 0,
        numero_consecutivo=cotizacion.numero_consecutivo,
        id_cliente=cotizacion.id_cliente,
        id_usuario=cotizacion.id_usuario,
        fecha_emision=cotizacion.fecha_emision,
        fecha_vencimiento=cotizacion.fecha_vencimiento,
        estado=cotizacion.estado,
        subtotal=cotizacion.subtotal,
        impuestos=cotizacion.impuestos,
        descuento=cotizacion.descuento,
        total=cotizacion.total,
        observaciones=cotizacion.observaciones,
        created_at=cotizacion.created_at,
        updated_at=cotizacion.updated_at,
        detalles=[detalle_to_response(d) for d in cotizacion.detalles],
    )
