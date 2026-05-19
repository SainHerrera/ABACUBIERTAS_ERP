from sqlalchemy import Column, Integer, String, Text, DateTime, func
from sqlalchemy.dialects.mysql import JSON
from app.infrastructure.database.base import Base


class AuditoriaLogModel(Base):
    __tablename__ = "auditoria_log"

    id_auditoria = Column("id_auditoria", Integer, primary_key=True, autoincrement=True)
    id_usuario = Column("id_usuario", Integer, nullable=False, index=True)
    correo_usuario = Column("correo_usuario", String(150), nullable=False)
    accion = Column("accion", String(50), nullable=False, index=True)
    entidad = Column("entidad", String(50), nullable=False, index=True)
    id_entidad = Column("id_entidad", Integer, nullable=True)
    valor_anterior = Column("valor_anterior", JSON, nullable=True)
    valor_nuevo = Column("valor_nuevo", JSON, nullable=True)
    direccion_ip = Column("direccion_ip", String(45), nullable=True)
    created_at = Column("created_at", DateTime, nullable=False, server_default=func.now(), index=True)
