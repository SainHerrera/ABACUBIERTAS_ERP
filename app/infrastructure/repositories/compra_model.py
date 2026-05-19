from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SAEnum, Numeric, ForeignKey, func
from app.infrastructure.database.base import Base


class CompraModel(Base):
    __tablename__ = "orden_compra"

    id_orden_compra = Column("id_orden_compra", Integer, primary_key=True, autoincrement=True, index=True)
    numero_orden = Column("numero_orden", String(20), unique=True, nullable=True, index=True)
    id_proveedor = Column("id_proveedor", Integer, ForeignKey("proveedor.id_proveedor", ondelete="RESTRICT"), nullable=False, index=True)
    id_usuario = Column("id_usuario", Integer, ForeignKey("usuario.id_usuario", ondelete="RESTRICT"), nullable=False)
    fecha = Column("fecha", DateTime, nullable=False, server_default=func.now())
    estado = Column(
        "estado",
        SAEnum("borrador", "enviada", "recibida_parcial", "recibida", "cancelada", name="orden_compra_estado"),
        nullable=False,
        server_default="borrador",
        index=True,
    )
    total = Column("total", Numeric(14, 2), nullable=False, server_default="0.00")
    observaciones = Column("observaciones", Text, nullable=True)
    created_at = Column("created_at", DateTime, nullable=False, server_default=func.now())
    updated_at = Column("updated_at", DateTime, nullable=False, server_default=func.now(), onupdate=func.now())


class DetalleCompraModel(Base):
    __tablename__ = "detalle_orden_compra"

    id_detalle_compra = Column("id_detalle_compra", Integer, primary_key=True, autoincrement=True, index=True)
    id_orden_compra = Column("id_orden_compra", Integer, ForeignKey("orden_compra.id_orden_compra", ondelete="CASCADE"), nullable=False, index=True)
    id_producto = Column("id_producto", Integer, ForeignKey("producto.id_producto", ondelete="RESTRICT"), nullable=False)
    descripcion = Column("descripcion", Text, nullable=True)
    cantidad = Column("cantidad", Integer, nullable=False, server_default="1")
    costo_unitario = Column("costo_unitario", Numeric(12, 2), nullable=False)
    descuento = Column("descuento", Numeric(12, 2), nullable=False, server_default="0.00")
    subtotal = Column("subtotal", Numeric(14, 2), nullable=False)
