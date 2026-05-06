from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Enum as SAEnum, Float, ForeignKey, JSON, func
from app.infrastructure.database.base import Base


class Cliente(Base):
    __tablename__ = "cliente"

    id_cliente = Column("id_cliente", Integer, primary_key=True, autoincrement=True)
    nombre = Column("nombre", String(200), nullable=False)
    nit_cc = Column("nit_cc", String(30), unique=True, nullable=False)
    telefono = Column("telefono", String(20), nullable=True)
    email = Column("email", String(150), nullable=True)
    direccion = Column("direccion", String(300), nullable=True)
    activo = Column("activo", Boolean, nullable=False, server_default="1")
    created_at = Column("created_at", DateTime, nullable=False, server_default=func.now())
    updated_at = Column("updated_at", DateTime, nullable=False, server_default=func.now(), onupdate=func.now())


class Proveedor(Base):
    __tablename__ = "proveedor"

    id_proveedor = Column("id_proveedor", Integer, primary_key=True, autoincrement=True)
    nombre = Column("nombre", String(200), nullable=False)
    nit = Column("nit", String(30), unique=True, nullable=False)
    contacto = Column("contacto", String(150), nullable=True)
    telefono = Column("telefono", String(20), nullable=True)
    email = Column("email", String(150), nullable=True)
    condiciones_pago = Column("condiciones_pago", String(200), nullable=True)
    activo = Column("activo", Boolean, nullable=False, server_default="1")
    created_at = Column("created_at", DateTime, nullable=False, server_default=func.now())
    updated_at = Column("updated_at", DateTime, nullable=False, server_default=func.now(), onupdate=func.now())


class Producto(Base):
    __tablename__ = "producto"

    id_producto = Column("id_producto", Integer, primary_key=True, autoincrement=True)
    nombre = Column("nombre", String(200), nullable=False)
    descripcion = Column("descripcion", Text, nullable=True)
    unidad_medida = Column("unidad_medida", String(50), nullable=False, server_default="unidad")
    precio_unitario = Column("precio_unitario", Float, nullable=False, server_default="0")
    stock_actual = Column("stock_actual", Integer, nullable=False, server_default="0")
    stock_minimo = Column("stock_minimo", Integer, nullable=False, server_default="0")
    id_proveedor = Column("id_proveedor", Integer, ForeignKey("proveedor.id_proveedor", ondelete="SET NULL"), nullable=True)
    activo = Column("activo", Boolean, nullable=False, server_default="1")
    created_at = Column("created_at", DateTime, nullable=False, server_default=func.now())
    updated_at = Column("updated_at", DateTime, nullable=False, server_default=func.now(), onupdate=func.now())


class Cotizacion(Base):
    __tablename__ = "cotizacion"

    id_cotizacion = Column("id_cotizacion", Integer, primary_key=True, autoincrement=True)
    id_cliente = Column("id_cliente", Integer, ForeignKey("cliente.id_cliente", ondelete="RESTRICT"), nullable=False)
    id_usuario = Column("id_usuario", Integer, ForeignKey("usuario.id_usuario", ondelete="RESTRICT"), nullable=False)
    fecha = Column("fecha", DateTime, nullable=False, server_default=func.now())
    estado = Column(
        "estado",
        SAEnum("borrador", "enviada", "aprobada", "rechazada", "vencida", name="cotizacion_estado"),
        nullable=False,
        server_default="borrador",
    )
    subtotal = Column("subtotal", Float, nullable=False, server_default="0")
    impuestos = Column("impuestos", Float, nullable=False, server_default="0")
    total = Column("total", Float, nullable=False, server_default="0")
    observaciones = Column("observaciones", Text, nullable=True)
    created_at = Column("created_at", DateTime, nullable=False, server_default=func.now())
    updated_at = Column("updated_at", DateTime, nullable=False, server_default=func.now(), onupdate=func.now())


class DetalleCotizacion(Base):
    __tablename__ = "detalle_cotizacion"

    id_detalle = Column("id_detalle", Integer, primary_key=True, autoincrement=True)
    id_cotizacion = Column("id_cotizacion", Integer, ForeignKey("cotizacion.id_cotizacion", ondelete="CASCADE"), nullable=False)
    id_producto = Column("id_producto", Integer, ForeignKey("producto.id_producto", ondelete="RESTRICT"), nullable=False)
    cantidad = Column("cantidad", Integer, nullable=False, server_default="1")
    precio_unitario = Column("precio_unitario", Float, nullable=False)
    subtotal = Column("subtotal", Float, nullable=False)


class OrdenVenta(Base):
    __tablename__ = "orden_venta"

    id_orden_venta = Column("id_orden_venta", Integer, primary_key=True, autoincrement=True)
    id_cotizacion = Column("id_cotizacion", Integer, ForeignKey("cotizacion.id_cotizacion", ondelete="SET NULL"), nullable=True)
    id_cliente = Column("id_cliente", Integer, ForeignKey("cliente.id_cliente", ondelete="RESTRICT"), nullable=False)
    id_usuario = Column("id_usuario", Integer, ForeignKey("usuario.id_usuario", ondelete="RESTRICT"), nullable=False)
    fecha = Column("fecha", DateTime, nullable=False, server_default=func.now())
    estado = Column(
        "estado",
        SAEnum("pendiente", "en_proceso", "entregada", "cancelada", name="orden_venta_estado"),
        nullable=False,
        server_default="pendiente",
    )
    total = Column("total", Float, nullable=False, server_default="0")
    observaciones = Column("observaciones", Text, nullable=True)
    created_at = Column("created_at", DateTime, nullable=False, server_default=func.now())
    updated_at = Column("updated_at", DateTime, nullable=False, server_default=func.now(), onupdate=func.now())


class OrdenCompra(Base):
    __tablename__ = "orden_compra"

    id_orden_compra = Column("id_orden_compra", Integer, primary_key=True, autoincrement=True)
    id_proveedor = Column("id_proveedor", Integer, ForeignKey("proveedor.id_proveedor", ondelete="RESTRICT"), nullable=False)
    id_usuario = Column("id_usuario", Integer, ForeignKey("usuario.id_usuario", ondelete="RESTRICT"), nullable=False)
    fecha = Column("fecha", DateTime, nullable=False, server_default=func.now())
    estado = Column(
        "estado",
        SAEnum("borrador", "enviada", "recibida_parcial", "recibida", "cancelada", name="orden_compra_estado"),
        nullable=False,
        server_default="borrador",
    )
    total = Column("total", Float, nullable=False, server_default="0")
    observaciones = Column("observaciones", Text, nullable=True)
    created_at = Column("created_at", DateTime, nullable=False, server_default=func.now())
    updated_at = Column("updated_at", DateTime, nullable=False, server_default=func.now(), onupdate=func.now())


class DetalleOrdenCompra(Base):
    __tablename__ = "detalle_orden_compra"

    id_detalle_compra = Column("id_detalle_compra", Integer, primary_key=True, autoincrement=True)
    id_orden_compra = Column("id_orden_compra", Integer, ForeignKey("orden_compra.id_orden_compra", ondelete="CASCADE"), nullable=False)
    id_producto = Column("id_producto", Integer, ForeignKey("producto.id_producto", ondelete="RESTRICT"), nullable=False)
    cantidad = Column("cantidad", Integer, nullable=False, server_default="1")
    precio_unitario = Column("precio_unitario", Float, nullable=False)
    subtotal = Column("subtotal", Float, nullable=False)


class MovimientoInventario(Base):
    __tablename__ = "movimiento_inventario"

    id_movimiento = Column("id_movimiento", Integer, primary_key=True, autoincrement=True)
    id_producto = Column("id_producto", Integer, ForeignKey("producto.id_producto", ondelete="RESTRICT"), nullable=False)
    tipo = Column(
        "tipo",
        SAEnum("entrada", "salida", "ajuste", name="movimiento_tipo"),
        nullable=False,
    )
    cantidad = Column("cantidad", Integer, nullable=False)
    referencia = Column("referencia", String(100), nullable=True)
    id_usuario = Column("id_usuario", Integer, ForeignKey("usuario.id_usuario", ondelete="RESTRICT"), nullable=False)
    fecha = Column("fecha", DateTime, nullable=False, server_default=func.now())
    nota = Column("nota", Text, nullable=True)


class Reporte(Base):
    __tablename__ = "reporte"

    id_reporte = Column("id_reporte", Integer, primary_key=True, autoincrement=True)
    id_usuario = Column("id_usuario", Integer, ForeignKey("usuario.id_usuario", ondelete="RESTRICT"), nullable=False)
    tipo = Column(
        "tipo",
        SAEnum("ventas", "inventario", "compras", "financiero", "clientes", name="reporte_tipo"),
        nullable=False,
    )
    fecha_generacion = Column("fecha_generacion", DateTime, nullable=False, server_default=func.now())
    parametros = Column("parametros", JSON, nullable=True)
