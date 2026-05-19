from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Enum as SAEnum, func
from app.infrastructure.database.base import Base


class ClienteModel(Base):
    __tablename__ = "cliente"

    id_cliente = Column("id_cliente", Integer, primary_key=True, autoincrement=True, index=True)
    tipo_cliente = Column(
        "tipo_cliente",
        SAEnum("empresa", "persona_natural", name="cliente_tipo"),
        nullable=False,
        server_default="persona_natural",
    )
    nombre_razon_social = Column("nombre_razon_social", String(200), nullable=False, index=True)
    nit_cc = Column("nit_cc", String(30), unique=True, nullable=False, index=True)
    nombre_contacto = Column("nombre_contacto", String(150), nullable=True)
    telefono = Column("telefono", String(20), nullable=True)
    email = Column("email", String(150), nullable=True)
    direccion = Column("direccion", String(300), nullable=True)
    ciudad = Column("ciudad", String(100), nullable=True)
    observaciones = Column("observaciones", Text, nullable=True)
    estado = Column(
        "estado",
        SAEnum("activo", "inactivo", "prospecto", "frecuente", "corporativo", name="cliente_estado"),
        nullable=False,
        server_default="activo",
    )
    activo = Column("activo", Boolean, nullable=False, server_default="1")
    created_at = Column("created_at", DateTime, nullable=False, server_default=func.now())
    updated_at = Column("updated_at", DateTime, nullable=False, server_default=func.now(), onupdate=func.now())
