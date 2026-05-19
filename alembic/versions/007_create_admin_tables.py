"""create admin tables: empresa and configuracion_sistema

Revision ID: 007
Revises: 006
Create Date: 2026-05-18 00:00:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "007"
down_revision: Union[str, None] = "006"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "empresa",
        sa.Column("id_empresa", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("nombre", sa.String(200), nullable=False),
        sa.Column("nit", sa.String(30), nullable=False, unique=True),
        sa.Column("direccion", sa.String(300), nullable=True),
        sa.Column("telefono", sa.String(20), nullable=True),
        sa.Column("email", sa.String(150), nullable=True),
        sa.Column("logo_url", sa.String(500), nullable=True),
        sa.Column("regimen", sa.String(100), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id_empresa"),
    )

    op.create_table(
        "configuracion_sistema",
        sa.Column("id_config", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("seccion", sa.String(50), nullable=False),
        sa.Column("clave", sa.String(100), nullable=False),
        sa.Column("valor", sa.Text(), nullable=False),
        sa.Column("descripcion", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id_config"),
    )
    op.create_index("idx_config_seccion", "configuracion_sistema", ["seccion"])
    op.create_index("idx_config_seccion_clave", "configuracion_sistema", ["seccion", "clave"], unique=True)


def downgrade() -> None:
    op.drop_index("idx_config_seccion_clave", table_name="configuracion_sistema")
    op.drop_index("idx_config_seccion", table_name="configuracion_sistema")
    op.drop_table("configuracion_sistema")
    op.drop_table("empresa")
