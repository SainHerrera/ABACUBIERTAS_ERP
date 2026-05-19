from enum import Enum


class ProveedorEstado(str, Enum):
    ACTIVO = "activo"
    INACTIVO = "inactivo"
    PENDIENTE = "pendiente"
    EVALUACION = "evaluacion"
    PREFERENTE = "preferente"


class CategoriaMaterial(str, Enum):
    GENERAL = "general"
    MATERIA_PRIMA = "materia_prima"
    EMPAQUES = "empaques"
    HERRAMIENTAS = "herramientas"
    SERVICIOS = "servicios"
    OTROS = "otros"
