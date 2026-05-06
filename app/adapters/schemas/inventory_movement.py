from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.domain.value_objects.movement_type import MovementType


class MovementEntryCreate(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)
    reference: Optional[str] = Field(None, max_length=100)
    note: Optional[str] = None


class MovementOutputCreate(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)
    reference: Optional[str] = Field(None, max_length=100)
    note: Optional[str] = None


class MovementAdjustmentCreate(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., ge=0)
    reference: Optional[str] = Field(None, max_length=100)
    note: Optional[str] = None


class MovementResponse(BaseModel):
    id_movimiento: int
    id_producto: int
    tipo: MovementType
    cantidad: int
    referencia: Optional[str]
    id_usuario: int
    fecha: datetime
    nota: Optional[str]

    class Config:
        from_attributes = True


class MovementListResponse(BaseModel):
    items: list[MovementResponse]
    total: int
    skip: int
    limit: int
