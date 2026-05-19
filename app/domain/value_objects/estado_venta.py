from enum import Enum


class EstadoVenta(str, Enum):
    PENDIENTE = "pendiente"
    EN_PROCESO = "en_proceso"
    ENTREGADA = "entregada"
    CANCELADA = "cancelada"
