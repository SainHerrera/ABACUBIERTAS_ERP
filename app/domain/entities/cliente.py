from dataclasses import dataclass, field
from datetime import datetime

from app.domain.value_objects.cliente_estado import ClienteEstado, TipoCliente


@dataclass
class Cliente:
    id_cliente: int | None = field(default=None)
    tipo_cliente: TipoCliente = TipoCliente.PERSONA_NATURAL
    nombre_razon_social: str = ""
    nit_cc: str = ""
    nombre_contacto: str | None = None
    telefono: str | None = None
    email: str | None = None
    direccion: str | None = None
    ciudad: str | None = None
    observaciones: str | None = None
    estado: ClienteEstado = ClienteEstado.ACTIVO
    created_at: datetime | None = field(default=None)
    updated_at: datetime | None = field(default=None)
