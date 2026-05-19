from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Empresa:
    id_empresa: int | None = field(default=None)
    nombre: str = ""
    nit: str = ""
    direccion: str | None = None
    telefono: str | None = None
    email: str | None = None
    logo_url: str | None = None
    regimen: str | None = None
    created_at: datetime | None = field(default=None)
    updated_at: datetime | None = field(default=None)


@dataclass
class ConfiguracionSistema:
    id_config: int | None = field(default=None)
    seccion: str = "general"
    clave: str = ""
    valor: str = ""
    descripcion: str | None = None
    created_at: datetime | None = field(default=None)
    updated_at: datetime | None = field(default=None)
