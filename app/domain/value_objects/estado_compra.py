from enum import Enum


class EstadoCompra(str, Enum):
    BORRADOR = "borrador"
    ENVIADA = "enviada"
    RECIBIDA_PARCIAL = "recibida_parcial"
    RECIBIDA = "recibida"
    CANCELADA = "cancelada"
