"""create notification table

Revision ID: 009
Revises: 008
Create Date: 2026-05-18 00:00:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "009"
down_revision: Union[str, None] = "008"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "notificacion",
        sa.Column("id_notificacion", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id_usuario", sa.Integer(), nullable=True, index=True),
        sa.Column("rol", sa.String(50), nullable=True, index=True),
        sa.Column("tipo", sa.String(50), nullable=False, index=True),
        sa.Column("titulo", sa.String(200), nullable=False),
        sa.Column("mensaje", sa.Text(), nullable=False),
        sa.Column("entidad", sa.String(50), nullable=True),
        sa.Column("id_entidad", sa.Integer(), nullable=True),
        sa.Column("leida", sa.Boolean(), nullable=False, server_default=sa.text("0"), index=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now(), index=True),
        sa.PrimaryKeyConstraint("id_notificacion"),
    )


def downgrade() -> None:
    op.drop_table("notificacion")
