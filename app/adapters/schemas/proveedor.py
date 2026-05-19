from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.domain.entities.proveedor import Proveedor
from app.domain.value_objects.proveedor_estado import CategoriaMaterial, ProveedorEstado


class ProveedorCreate(BaseModel):
    nombre_empresa: str = Field(..., min_length=1, max_length=200)
    nit: str = Field(..., min_length=5, max_length=30)
    contacto: Optional[str] = Field(None, max_length=150)
    telefono: Optional[str] = Field(None, max_length=20)
    email: Optional[EmailStr] = None
    direccion: Optional[str] = Field(None, max_length=300)
    ciudad: Optional[str] = Field(None, max_length=100)
    categoria_material: CategoriaMaterial = CategoriaMaterial.GENERAL
    condiciones_pago: Optional[str] = Field(None, max_length=200)
    observaciones: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "nombre_empresa": "Proveedor XYZ Ltda",
                    "nit": "800123456-7",
                    "contacto": "María Gómez",
                    "telefono": "3107654321",
                    "email": "ventas@xyzltda.com",
                    "direccion": "Av. Siempre Viva #1-23",
                    "ciudad": "Medellín",
                    "categoria_material": "ferreteria",
                    "condiciones_pago": "30 días",
                    "observaciones": "Proveedor certificado",
                }
            ]
        }
    }

    @field_validator("nit")
    @classmethod
    def nit_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("NIT cannot be empty")
        return v.strip()


class ProveedorUpdate(BaseModel):
    nombre_empresa: Optional[str] = Field(None, min_length=1, max_length=200)
    nit: Optional[str] = Field(None, min_length=5, max_length=30)
    contacto: Optional[str] = Field(None, max_length=150)
    telefono: Optional[str] = Field(None, max_length=20)
    email: Optional[EmailStr] = None
    direccion: Optional[str] = Field(None, max_length=300)
    ciudad: Optional[str] = Field(None, max_length=100)
    categoria_material: Optional[CategoriaMaterial] = None
    condiciones_pago: Optional[str] = Field(None, max_length=200)
    observaciones: Optional[str] = None
    estado: Optional[ProveedorEstado] = None


class ProveedorResponse(BaseModel):
    id_proveedor: int
    nombre_empresa: str
    nit: str
    contacto: Optional[str]
    telefono: Optional[str]
    email: Optional[str]
    direccion: Optional[str]
    ciudad: Optional[str]
    categoria_material: CategoriaMaterial
    condiciones_pago: Optional[str]
    observaciones: Optional[str]
    estado: ProveedorEstado
    activo: bool

    class Config:
        from_attributes = True


class ProveedorListResponse(BaseModel):
    items: list[ProveedorResponse]
    total: int
    skip: int
    limit: int


def proveedor_to_response(proveedor: Proveedor) -> ProveedorResponse:
    return ProveedorResponse(
        id_proveedor=proveedor.id_proveedor,
        nombre_empresa=proveedor.nombre_empresa,
        nit=proveedor.nit,
        contacto=proveedor.contacto,
        telefono=proveedor.telefono,
        email=proveedor.email,
        direccion=proveedor.direccion,
        ciudad=proveedor.ciudad,
        categoria_material=proveedor.categoria_material,
        condiciones_pago=proveedor.condiciones_pago,
        observaciones=proveedor.observaciones,
        estado=proveedor.estado,
        activo=True,
    )
