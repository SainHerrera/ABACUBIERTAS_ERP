from enum import Enum


class MovementType(str, Enum):
    IN = "entrada"
    OUT = "salida"
    ADJUSTMENT = "ajuste"
