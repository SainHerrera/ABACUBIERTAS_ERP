"""add new proveedor fields (nombre_empresa, direccion, ciudad, categoria_material, observaciones, estado)

Revision ID: 003
Revises: 002
Create Date: 2026-05-18 00:00:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "003"
down_revision: Union[str, None] = "002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        ALTER TABLE proveedor
        ADD COLUMN nombre_empresa VARCHAR(200) NOT NULL DEFAULT '' AFTER id_proveedor,
        ADD COLUMN direccion VARCHAR(300) DEFAULT NULL AFTER email,
        ADD COLUMN ciudad VARCHAR(100) DEFAULT NULL AFTER direccion,
        ADD COLUMN categoria_material ENUM('general', 'materia_prima', 'empaques', 'herramientas', 'servicios', 'otros')
            NOT NULL DEFAULT 'general' AFTER ciudad,
        ADD COLUMN observaciones TEXT DEFAULT NULL AFTER condiciones_pago,
        ADD COLUMN estado ENUM('activo', 'inactivo', 'pendiente', 'evaluacion', 'preferente')
            NOT NULL DEFAULT 'activo' AFTER observaciones
    """)

    op.execute("""
        UPDATE proveedor SET nombre_empresa = nombre WHERE nombre_empresa = ''
    """)

    op.execute("""
        ALTER TABLE proveedor
        MODIFY COLUMN nombre_empresa VARCHAR(200) NOT NULL,
        ADD INDEX idx_proveedor_nombre_empresa (nombre_empresa),
        ADD INDEX idx_proveedor_estado (estado),
        ADD INDEX idx_proveedor_categoria (categoria_material)
    """)


def downgrade() -> None:
    op.execute("""
        ALTER TABLE proveedor
        DROP COLUMN estado,
        DROP COLUMN observaciones,
        DROP COLUMN categoria_material,
        DROP COLUMN ciudad,
        DROP COLUMN direccion,
        DROP COLUMN nombre_empresa
    """)
    op.execute("DROP INDEX idx_proveedor_nombre_empresa ON proveedor")
    op.execute("DROP INDEX idx_proveedor_estado ON proveedor")
    op.execute("DROP INDEX idx_proveedor_categoria ON proveedor")
