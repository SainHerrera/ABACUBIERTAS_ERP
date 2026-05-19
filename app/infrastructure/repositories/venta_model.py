from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SAEnum, Numeric, ForeignKey, func
from app.infrastructure.database.base import Base


class VentaModel(Base):
    __tablename__ = "orden_venta"

    id_orden_venta = Column("id_orden_venta", Integer, primary_key=True, autoincrement=True, index=True)
    numero_orden = Column("numero_orden", String(20), unique=True, nullable=True, index=True)
    id_cliente = Column("id_cliente", Integer, ForeignKey("cliente.id_cliente", ondelete="RESTRICT"), nullable=False, index=True)
    id_cotizacion = Column("id_cotizacion", Integer, ForeignKey("cotizacion.id_cotizacion", ondelete="SET NULL"), nullable=True)
    id_usuario = Column("id_usuario", Integer, ForeignKey("usuario.id_usuario", ondelete="RESTRICT"), nullable=False)
    fecha_venta = Column("fecha_venta", DateTime, nullable=False, server_default=func.now())
    estado = Column(
        "estado",
        SAEnum("pendiente", "en_proceso", "entregada", "cancelada", name="orden_venta_estado"),
        nullable=False,
        server_default="pendiente",
        index=True,
    )
    total = Column("total", Numeric(14, 2), nullable=False, server_default="0.00")
    observaciones = Column("observaciones", Text, nullable=True)
    created_at = Column("created_at", DateTime, nullable=False, server_default=func.now())
    updated_at = Column("updated_at", DateTime, nullable=False, server_default=func.now(), onupdate=func.now())


class DetalleVentaModel(Base):
    __tablename__ = "detalle_orden_venta"

    id_detalle_venta = Column("id_detalle_venta", Integer, primary_key=True, autoincrement=True, index=True)
    id_orden_venta = Column("id_orden_venta", Integer, ForeignKey("orden_venta.id_orden_venta", ondelete="CASCADE"), nullable=False, index=True)
    id_producto = Column("id_producto", Integer, ForeignKey("producto.id_producto", ondelete="RESTRICT"), nullable=False)
    descripcion = Column("descripcion", Text, nullable=True)
    cantidad = Column("cantidad", Integer, nullable=False, server_default="1")
    precio_unitario = Column("precio_unitario", Numeric(12, 2), nullable=False)
    descuento = Column("descuento", Numeric(12, 2), nullable=False, server_default="0.00")
    subtotal = Column("subtotal", Numeric(14, 2), nullable=False)
