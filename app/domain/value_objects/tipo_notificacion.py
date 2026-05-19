from enum import Enum


class TipoNotificacion(str, Enum):
    STOCK_BAJO = "stock_bajo"
    COMPRA_PENDIENTE = "compra_pendiente"
    COTIZACION_VENCIDA = "cotizacion_vencida"
    ALERTA_ADMIN = "alerta_admin"
    INFO = "info"
