from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Enum as SAEnum, func
from app.infrastructure.database.base import Base


class ProveedorModel(Base):
    __tablename__ = "proveedor"

    id_proveedor = Column("id_proveedor", Integer, primary_key=True, autoincrement=True, index=True)
    nombre_empresa = Column("nombre_empresa", String(200), nullable=False, index=True)
    nit = Column("nit", String(30), unique=True, nullable=False, index=True)
    contacto = Column("contacto", String(150), nullable=True)
    telefono = Column("telefono", String(20), nullable=True)
    email = Column("email", String(150), nullable=True)
    direccion = Column("direccion", String(300), nullable=True)
    ciudad = Column("ciudad", String(100), nullable=True)
    categoria_material = Column(
        "categoria_material",
        SAEnum("general", "materia_prima", "empaques", "herramientas", "servicios", "otros", name="categoria_material"),
        nullable=False,
        server_default="general",
    )
    condiciones_pago = Column("condiciones_pago", String(200), nullable=True)
    observaciones = Column("observaciones", Text, nullable=True)
    estado = Column(
        "estado",
        SAEnum("activo", "inactivo", "pendiente", "evaluacion", "preferente", name="proveedor_estado"),
        nullable=False,
        server_default="activo",
    )
    activo = Column("activo", Boolean, nullable=False, server_default="1")
    created_at = Column("created_at", DateTime, nullable=False, server_default=func.now())
    updated_at = Column("updated_at", DateTime, nullable=False, server_default=func.now(), onupdate=func.now())
