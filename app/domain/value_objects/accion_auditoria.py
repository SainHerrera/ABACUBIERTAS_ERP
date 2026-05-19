from enum import Enum


class AccionAuditoria(str, Enum):
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    LOGIN = "login"
    APPROVE = "approve"
    REJECT = "reject"
    CANCEL = "cancel"
    RECEIVE = "receive"
    CONVERT = "convert"


class EntidadAuditoria(str, Enum):
    PRODUCTO = "producto"
    CLIENTE = "cliente"
    PROVEEDOR = "proveedor"
    COTIZACION = "cotizacion"
    VENTA = "venta"
    COMPRA = "compra"
    CONFIG = "config"
    USUARIO = "usuario"
    EMPRESA = "empresa"
    AUDITORIA = "auditoria"
