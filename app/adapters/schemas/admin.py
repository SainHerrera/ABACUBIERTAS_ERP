from typing import Optional

from pydantic import BaseModel, Field


class EmpresaCreate(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=200)
    nit: str = Field(..., min_length=3, max_length=30)
    direccion: Optional[str] = Field(None, max_length=300)
    telefono: Optional[str] = Field(None, max_length=20)
    email: Optional[str] = Field(None, max_length=150)
    logo_url: Optional[str] = Field(None, max_length=500)
    regimen: Optional[str] = Field(None, max_length=100)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "nombre": "Abacubiertas S.A.S.",
                    "nit": "900123456-7",
                    "direccion": "Calle 123 #45-67",
                    "telefono": "3001234567",
                    "email": "info@abacubiertas.com",
                    "regimen": "comun",
                }
            ]
        }
    }


class EmpresaResponse(BaseModel):
    id_empresa: int
    nombre: str
    nit: str
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[str] = None
    logo_url: Optional[str] = None
    regimen: Optional[str] = None

    class Config:
        from_attributes = True


class ConfigCreate(BaseModel):
    seccion: str = Field(default="general", max_length=50)
    clave: str = Field(..., min_length=1, max_length=100)
    valor: str = Field(..., min_length=1)
    descripcion: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "seccion": "impuesto",
                    "clave": "iva",
                    "valor": "19.00",
                    "descripcion": "Impuesto al Valor Agregado",
                }
            ]
        }
    }


class ConfigUpdate(BaseModel):
    seccion: Optional[str] = Field(None, max_length=50)
    clave: Optional[str] = Field(None, min_length=1, max_length=100)
    valor: Optional[str] = Field(None, min_length=1)
    descripcion: Optional[str] = None


class ConfigResponse(BaseModel):
    id_config: int
    seccion: str
    clave: str
    valor: str
    descripcion: Optional[str] = None

    class Config:
        from_attributes = True


class ConfigListResponse(BaseModel):
    items: list[ConfigResponse]
    total: int
    skip: int
    limit: int
