from dataclasses import dataclass, field
from datetime import datetime

from app.domain.value_objects.proveedor_estado import CategoriaMaterial, ProveedorEstado


@dataclass
class Proveedor:
    id_proveedor: int | None = field(default=None)
    nombre_empresa: str = ""
    nit: str = ""
    contacto: str | None = None
    telefono: str | None = None
    email: str | None = None
    direccion: str | None = None
    ciudad: str | None = None
    categoria_material: CategoriaMaterial = CategoriaMaterial.GENERAL
    condiciones_pago: str | None = None
    observaciones: str | None = None
    estado: ProveedorEstado = ProveedorEstado.ACTIVO
    created_at: datetime | None = field(default=None)
    updated_at: datetime | None = field(default=None)
