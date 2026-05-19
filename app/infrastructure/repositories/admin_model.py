from sqlalchemy import Column, Integer, String, Text, DateTime, func
from app.infrastructure.database.base import Base


class EmpresaModel(Base):
    __tablename__ = "empresa"

    id_empresa = Column("id_empresa", Integer, primary_key=True, autoincrement=True)
    nombre = Column("nombre", String(200), nullable=False)
    nit = Column("nit", String(30), unique=True, nullable=False)
    direccion = Column("direccion", String(300), nullable=True)
    telefono = Column("telefono", String(20), nullable=True)
    email = Column("email", String(150), nullable=True)
    logo_url = Column("logo_url", String(500), nullable=True)
    regimen = Column("regimen", String(100), nullable=True)
    created_at = Column("created_at", DateTime, nullable=False, server_default=func.now())
    updated_at = Column("updated_at", DateTime, nullable=False, server_default=func.now(), onupdate=func.now())


class ConfiguracionModel(Base):
    __tablename__ = "configuracion_sistema"

    id_config = Column("id_config", Integer, primary_key=True, autoincrement=True)
    seccion = Column("seccion", String(50), nullable=False, index=True)
    clave = Column("clave", String(100), nullable=False)
    valor = Column("valor", Text, nullable=False)
    descripcion = Column("descripcion", Text, nullable=True)
    created_at = Column("created_at", DateTime, nullable=False, server_default=func.now())
    updated_at = Column("updated_at", DateTime, nullable=False, server_default=func.now(), onupdate=func.now())
