"""add new cliente fields (tipo_cliente, nombre_contacto, ciudad, estado)

Revision ID: 002
Revises: 001
Create Date: 2026-05-18 00:00:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        ALTER TABLE cliente
        ADD COLUMN tipo_cliente ENUM('empresa', 'persona_natural')
            NOT NULL DEFAULT 'persona_natural' AFTER id_cliente,
        ADD COLUMN nombre_razon_social VARCHAR(200)
            NOT NULL DEFAULT '' AFTER tipo_cliente,
        ADD COLUMN nombre_contacto VARCHAR(150) DEFAULT NULL AFTER nit_cc,
        ADD COLUMN ciudad VARCHAR(100) DEFAULT NULL AFTER direccion,
        ADD COLUMN observaciones TEXT DEFAULT NULL AFTER ciudad,
        ADD COLUMN estado ENUM('activo', 'inactivo', 'prospecto', 'frecuente', 'corporativo')
            NOT NULL DEFAULT 'activo' AFTER observaciones
    """)

    op.execute("""
        UPDATE cliente SET nombre_razon_social = nombre WHERE nombre_razon_social = ''
    """)

    op.execute("""
        ALTER TABLE cliente
        MODIFY COLUMN nombre_razon_social VARCHAR(200) NOT NULL,
        ADD INDEX idx_cliente_nombre_razon_social (nombre_razon_social),
        ADD INDEX idx_cliente_estado (estado)
    """)


def downgrade() -> None:
    op.execute("""
        ALTER TABLE cliente
        DROP COLUMN estado,
        DROP COLUMN observaciones,
        DROP COLUMN ciudad,
        DROP COLUMN nombre_contacto,
        DROP COLUMN nombre_razon_social,
        DROP COLUMN tipo_cliente
    """)
    op.execute("DROP INDEX idx_cliente_nombre_razon_social ON cliente")
    op.execute("DROP INDEX idx_cliente_estado ON cliente")
