from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.domain.value_objects.movement_type import MovementType


class MovementEntryCreate(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)
    reference: Optional[str] = Field(None, max_length=100)
    note: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "product_id": 1,
                    "quantity": 50,
                    "reference": "ENT-001",
                    "note": "Entrada inicial de inventario",
                }
            ]
        }
    }


class MovementOutputCreate(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)
    reference: Optional[str] = Field(None, max_length=100)
    note: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "product_id": 1,
                    "quantity": 10,
                    "reference": "SAL-001",
                    "note": "Salida por venta",
                }
            ]
        }
    }


class MovementAdjustmentCreate(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., ge=0)
    reference: Optional[str] = Field(None, max_length=100)
    note: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "product_id": 1,
                    "quantity": 200,
                    "reference": "AJU-001",
                    "note": "Ajuste por inventario físico",
                }
            ]
        }
    }


class MovementResponse(BaseModel):
    id_movimiento: int
    id_producto: int
    nombre_producto: Optional[str]
    tipo: MovementType
    cantidad: int
    referencia: Optional[str]
    id_usuario: int
    nombre_usuario: Optional[str]
    fecha: datetime
    nota: Optional[str]

    class Config:
        from_attributes = True


class MovementListResponse(BaseModel):
    items: list[MovementResponse]
    total: int
    skip: int
    limit: int
