from enum import Enum


class ClienteEstado(str, Enum):
    ACTIVO = "activo"
    INACTIVO = "inactivo"
    PROSPECTO = "prospecto"
    FRECUENTE = "frecuente"
    CORPORATIVO = "corporativo"


class TipoCliente(str, Enum):
    EMPRESA = "empresa"
    PERSONA_NATURAL = "persona_natural"
