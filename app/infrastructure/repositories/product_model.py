from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Numeric, ForeignKey, func
from app.infrastructure.database.base import Base


class ProductModel(Base):
    __tablename__ = "producto"

    id_producto = Column("id_producto", Integer, primary_key=True, autoincrement=True, index=True)
    nombre = Column("nombre", String(200), nullable=False)
    descripcion = Column("descripcion", Text, nullable=True)
    unidad_medida = Column("unidad_medida", String(50), nullable=False, server_default="unidad")
    precio_unitario = Column("precio_unitario", Numeric(12, 2), nullable=False, server_default="0.00")
    stock_actual = Column("stock_actual", Integer, nullable=False, server_default="0")
    stock_minimo = Column("stock_minimo", Integer, nullable=False, server_default="0")
    id_proveedor = Column(
        "id_proveedor",
        Integer,
        nullable=True,
    )
    activo = Column("activo", Boolean, nullable=False, server_default="1")
    created_at = Column("created_at", DateTime, nullable=False, server_default=func.now())
    updated_at = Column("updated_at", DateTime, nullable=False, server_default=func.now(), onupdate=func.now())
