"""create audit log table

Revision ID: 008
Revises: 007
Create Date: 2026-05-18 00:00:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "008"
down_revision: Union[str, None] = "007"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "auditoria_log",
        sa.Column("id_auditoria", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id_usuario", sa.Integer(), nullable=False, index=True),
        sa.Column("correo_usuario", sa.String(150), nullable=False),
        sa.Column("accion", sa.String(50), nullable=False, index=True),
        sa.Column("entidad", sa.String(50), nullable=False, index=True),
        sa.Column("id_entidad", sa.Integer(), nullable=True),
        sa.Column("valor_anterior", sa.JSON(), nullable=True),
        sa.Column("valor_nuevo", sa.JSON(), nullable=True),
        sa.Column("direccion_ip", sa.String(45), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.func.now(),
            index=True,
        ),
        sa.PrimaryKeyConstraint("id_auditoria"),
    )


def downgrade() -> None:
    op.drop_table("auditoria_log")
