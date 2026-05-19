from sqlalchemy import Column, Integer, String, Boolean, Text, DateTime, func
from app.infrastructure.database.base import Base


class NotificacionModel(Base):
    __tablename__ = "notificacion"

    id_notificacion = Column("id_notificacion", Integer, primary_key=True, autoincrement=True)
    id_usuario = Column("id_usuario", Integer, nullable=True, index=True)
    rol = Column("rol", String(50), nullable=True, index=True)
    tipo = Column("tipo", String(50), nullable=False, index=True)
    titulo = Column("titulo", String(200), nullable=False)
    mensaje = Column("mensaje", Text, nullable=False)
    entidad = Column("entidad", String(50), nullable=True)
    id_entidad = Column("id_entidad", Integer, nullable=True)
    leida = Column("leida", Boolean, nullable=False, default=False, index=True)
    created_at = Column("created_at", DateTime, nullable=False, server_default=func.now(), index=True)
