from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum as SAEnum, func
from app.infrastructure.database.base import Base


class UserModel(Base):
    __tablename__ = "usuario"

    id_usuario = Column("id_usuario", Integer, primary_key=True, autoincrement=True, index=True)
    nombre = Column("nombre", String(150), nullable=False)
    email = Column("email", String(150), unique=True, nullable=False, index=True)
    password_hash = Column("password_hash", String(255), nullable=False)
    rol = Column(
        "rol",
        SAEnum("gerencia", "ventas", "compras", "bodega", "admin", name="usuario_rol"),
        nullable=False,
        server_default="ventas",
    )
    activo = Column("activo", Boolean, nullable=False, server_default="1")
    created_at = Column("created_at", DateTime, nullable=False, server_default=func.now())
    updated_at = Column("updated_at", DateTime, nullable=False, server_default=func.now(), onupdate=func.now())
