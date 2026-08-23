from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field

from app.domain.entities.product import Product


class ProductCreate(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=200)
    descripcion: Optional[str] = None
    unidad_medida: str = Field(default="unidad", max_length=50)
    precio_unitario: Decimal = Field(default=Decimal("0.00"), ge=0)
    stock_inicial: int = Field(default=0, ge=0)
    stock_minimo: int = Field(default=0, ge=0)
    id_proveedor: Optional[int] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "nombre": "Tornillo galvanizado 1/2",
                    "descripcion": "Tornillo hexagonal galvanizado 1/2 pulgada",
                    "unidad_medida": "unidad",
                    "precio_unitario": 500.00,
                    "stock_inicial": 100,
                    "stock_minimo": 10,
                    "id_proveedor": 1,
                }
            ]
        }
    }


class ProductUpdate(BaseModel):
    nombre: Optional[str] = Field(None, min_length=1, max_length=200)
    descripcion: Optional[str] = None
    unidad_medida: Optional[str] = Field(None, max_length=50)
    precio_unitario: Optional[float] = Field(None, ge=0)
    stock_minimo: Optional[int] = Field(None, ge=0)
    id_proveedor: Optional[int] = None


class ProductResponse(BaseModel):
    id_producto: int
    nombre: str
    descripcion: Optional[str]
    unidad_medida: str
    precio_unitario: float
    stock_actual: int
    stock_minimo: int
    id_proveedor: Optional[int]
    nombre_proveedor: Optional[str]
    activo: bool
    status: str
    low_stock: bool

    class Config:
        from_attributes = True


class ProductListResponse(BaseModel):
    items: list[ProductResponse]
    total: int
    skip: int
    limit: int


def product_to_response(
    product: Product,
    provider_names: dict[int, str] | None = None,
) -> ProductResponse:
    return ProductResponse(
        id_producto=product.id_producto,
        nombre=product.nombre,
        descripcion=product.descripcion,
        unidad_medida=product.unidad_medida,
        precio_unitario=float(product.precio_unitario),
        stock_actual=product.stock_actual,
        stock_minimo=product.stock_minimo,
        id_proveedor=product.id_proveedor,
        nombre_proveedor=(
            provider_names.get(product.id_proveedor)
            if provider_names and product.id_proveedor is not None
            else None
        ),
        activo=product.activo,
        status=product.stock_status,
        low_stock=product.low_stock,
    )
