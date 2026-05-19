from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.domain.entities.cliente import Cliente
from app.domain.value_objects.cliente_estado import ClienteEstado, TipoCliente


class ClienteCreate(BaseModel):
    tipo_cliente: TipoCliente = TipoCliente.PERSONA_NATURAL
    nombre_razon_social: str = Field(..., min_length=1, max_length=200)
    nit_cc: str = Field(..., min_length=5, max_length=30)
    nombre_contacto: Optional[str] = Field(None, max_length=150)
    telefono: Optional[str] = Field(None, max_length=20)
    email: Optional[EmailStr] = None
    direccion: Optional[str] = Field(None, max_length=300)
    ciudad: Optional[str] = Field(None, max_length=100)
    observaciones: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "tipo_cliente": "persona_juridica",
                    "nombre_razon_social": "Cliente ABC SAS",
                    "nit_cc": "900123456-7",
                    "nombre_contacto": "Juan Pérez",
                    "telefono": "3001234567",
                    "email": "cliente@abc.com",
                    "direccion": "Calle 123 #45-67",
                    "ciudad": "Bogotá",
                    "observaciones": "Cliente frecuente",
                }
            ]
        }
    }

    @field_validator("nit_cc")
    @classmethod
    def nit_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("NIT/CC cannot be empty")
        return v.strip()


class ClienteUpdate(BaseModel):
    tipo_cliente: Optional[TipoCliente] = None
    nombre_razon_social: Optional[str] = Field(None, min_length=1, max_length=200)
    nit_cc: Optional[str] = Field(None, min_length=5, max_length=30)
    nombre_contacto: Optional[str] = Field(None, max_length=150)
    telefono: Optional[str] = Field(None, max_length=20)
    email: Optional[EmailStr] = None
    direccion: Optional[str] = Field(None, max_length=300)
    ciudad: Optional[str] = Field(None, max_length=100)
    observaciones: Optional[str] = None
    estado: Optional[ClienteEstado] = None


class ClienteResponse(BaseModel):
    id_cliente: int
    tipo_cliente: TipoCliente
    nombre_razon_social: str
    nit_cc: str
    nombre_contacto: Optional[str]
    telefono: Optional[str]
    email: Optional[str]
    direccion: Optional[str]
    ciudad: Optional[str]
    observaciones: Optional[str]
    estado: ClienteEstado
    activo: bool

    class Config:
        from_attributes = True


class ClienteListResponse(BaseModel):
    items: list[ClienteResponse]
    total: int
    skip: int
    limit: int


def cliente_to_response(cliente: Cliente) -> ClienteResponse:
    return ClienteResponse(
        id_cliente=cliente.id_cliente,
        tipo_cliente=cliente.tipo_cliente,
        nombre_razon_social=cliente.nombre_razon_social,
        nit_cc=cliente.nit_cc,
        nombre_contacto=cliente.nombre_contacto,
        telefono=cliente.telefono,
        email=cliente.email,
        direccion=cliente.direccion,
        ciudad=cliente.ciudad,
        observaciones=cliente.observaciones,
        estado=cliente.estado,
        activo=True,
    )
