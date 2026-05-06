from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SAEnum, ForeignKey, func
from app.infrastructure.database.base import Base


class MovementModel(Base):
    __tablename__ = "movimiento_inventario"

    id_movimiento = Column("id_movimiento", Integer, primary_key=True, autoincrement=True, index=True)
    id_producto = Column(
        "id_producto",
        Integer,
        ForeignKey("producto.id_producto", onupdate="CASCADE", ondelete="RESTRICT"),
        nullable=False,
    )
    tipo = Column("tipo", SAEnum("entrada", "salida", "ajuste", name="movimiento_tipo"), nullable=False)
    cantidad = Column("cantidad", Integer, nullable=False)
    referencia = Column("referencia", String(100), nullable=True)
    id_usuario = Column(
        "id_usuario",
        Integer,
        ForeignKey("usuario.id_usuario", onupdate="CASCADE", ondelete="RESTRICT"),
        nullable=False,
    )
    fecha = Column("fecha", DateTime, nullable=False, server_default=func.now())
    nota = Column("nota", Text, nullable=True)
