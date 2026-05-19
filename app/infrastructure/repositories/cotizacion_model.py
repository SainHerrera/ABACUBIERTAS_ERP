from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SAEnum, Numeric, ForeignKey, func
from app.infrastructure.database.base import Base


class CotizacionModel(Base):
    __tablename__ = "cotizacion"

    id_cotizacion = Column("id_cotizacion", Integer, primary_key=True, autoincrement=True, index=True)
    numero_consecutivo = Column("numero_consecutivo", String(20), unique=True, nullable=True, index=True)
    id_cliente = Column("id_cliente", Integer, ForeignKey("cliente.id_cliente", ondelete="RESTRICT"), nullable=False, index=True)
    id_usuario = Column("id_usuario", Integer, ForeignKey("usuario.id_usuario", ondelete="RESTRICT"), nullable=False)
    fecha_emision = Column("fecha_emision", DateTime, nullable=False, server_default=func.now())
    fecha_vencimiento = Column("fecha_vencimiento", DateTime, nullable=True)
    estado = Column(
        "estado",
        SAEnum("borrador", "enviada", "aprobada", "rechazada", "vencida", name="cotizacion_estado"),
        nullable=False,
        server_default="borrador",
        index=True,
    )
    subtotal = Column("subtotal", Numeric(14, 2), nullable=False, server_default="0.00")
    impuestos = Column("impuestos", Numeric(14, 2), nullable=False, server_default="0.00")
    descuento = Column("descuento", Numeric(14, 2), nullable=False, server_default="0.00")
    total = Column("total", Numeric(14, 2), nullable=False, server_default="0.00")
    observaciones = Column("observaciones", Text, nullable=True)
    created_at = Column("created_at", DateTime, nullable=False, server_default=func.now())
    updated_at = Column("updated_at", DateTime, nullable=False, server_default=func.now(), onupdate=func.now())


class DetalleCotizacionModel(Base):
    __tablename__ = "detalle_cotizacion"

    id_detalle = Column("id_detalle", Integer, primary_key=True, autoincrement=True, index=True)
    id_cotizacion = Column("id_cotizacion", Integer, ForeignKey("cotizacion.id_cotizacion", ondelete="CASCADE"), nullable=False, index=True)
    id_producto = Column("id_producto", Integer, ForeignKey("producto.id_producto", ondelete="RESTRICT"), nullable=False)
    descripcion = Column("descripcion", Text, nullable=True)
    cantidad = Column("cantidad", Integer, nullable=False, server_default="1")
    precio_unitario = Column("precio_unitario", Numeric(12, 2), nullable=False)
    descuento = Column("descuento", Numeric(12, 2), nullable=False, server_default="0.00")
    subtotal = Column("subtotal", Numeric(14, 2), nullable=False)
