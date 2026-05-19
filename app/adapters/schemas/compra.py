from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field

from app.domain.entities.orden_compra import OrdenCompra, DetalleOrdenCompra
from app.domain.value_objects.estado_compra import EstadoCompra


class DetalleCompraSchema(BaseModel):
    id_producto: int
    descripcion: Optional[str] = None
    cantidad: int = Field(default=1, ge=1)
    costo_unitario: Decimal = Field(..., decimal_places=2)
    descuento: Decimal = Field(default=Decimal("0.00"), decimal_places=2)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id_producto": 1,
                    "descripcion": "Tornillo galvanizado 1/2",
                    "cantidad": 100,
                    "costo_unitario": 400.00,
                    "descuento": 0.00,
                }
            ]
        }
    }


class DetalleCompraResponse(BaseModel):
    id_detalle_compra: int
    id_orden_compra: int
    id_producto: int
    descripcion: Optional[str] = None
    cantidad: int
    costo_unitario: Decimal
    descuento: Decimal
    subtotal: Decimal

    class Config:
        from_attributes = True


class CompraCreate(BaseModel):
    id_proveedor: int
    observaciones: Optional[str] = None
    detalles: list[DetalleCompraSchema] = Field(..., min_length=1)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id_proveedor": 1,
                    "observaciones": "Compra para reabastecimiento",
                    "detalles": [
                        {
                            "id_producto": 1,
                            "descripcion": "Tornillo galvanizado 1/2",
                            "cantidad": 100,
                            "costo_unitario": 400.00,
                            "descuento": 0.00,
                        },
                        {
                            "id_producto": 2,
                            "descripcion": "Martillo de carpintero",
                            "cantidad": 5,
                            "costo_unitario": 12000.00,
                            "descuento": 0.00,
                        },
                    ],
                }
            ]
        }
    }


class CompraUpdate(BaseModel):
    id_proveedor: Optional[int] = None
    observaciones: Optional[str] = None
    estado: Optional[EstadoCompra] = None
    detalles: Optional[list[DetalleCompraSchema]] = None


class CompraReceive(BaseModel):
    parcial: bool = False


class CompraResponse(BaseModel):
    id_orden_compra: int
    numero_orden: Optional[str] = None
    id_proveedor: int
    id_usuario: int
    fecha: Optional[datetime] = None
    estado: EstadoCompra
    total: Decimal
    observaciones: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    detalles: list[DetalleCompraResponse] = []

    class Config:
        from_attributes = True


class CompraListResponse(BaseModel):
    items: list[CompraResponse]
    total: int
    skip: int
    limit: int


def detalle_compra_to_response(detalle: DetalleOrdenCompra) -> DetalleCompraResponse:
    return DetalleCompraResponse(
        id_detalle_compra=detalle.id_detalle_compra or 0,
        id_orden_compra=detalle.id_orden_compra or 0,
        id_producto=detalle.id_producto,
        descripcion=detalle.descripcion,
        cantidad=detalle.cantidad,
        costo_unitario=detalle.costo_unitario,
        descuento=detalle.descuento,
        subtotal=detalle.subtotal,
    )


def compra_to_response(orden: OrdenCompra) -> CompraResponse:
    return CompraResponse(
        id_orden_compra=orden.id_orden_compra or 0,
        numero_orden=orden.numero_orden,
        id_proveedor=orden.id_proveedor,
        id_usuario=orden.id_usuario,
        fecha=orden.fecha,
        estado=orden.estado,
        total=orden.total,
        observaciones=orden.observaciones,
        created_at=orden.created_at,
        updated_at=orden.updated_at,
        detalles=[detalle_compra_to_response(d) for d in orden.detalles],
    )
