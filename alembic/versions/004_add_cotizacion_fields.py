"""add cotizacion and detalle_cotizacion fields

Revision ID: 004
Revises: 003
Create Date: 2026-05-18 00:00:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "004"
down_revision: Union[str, None] = "003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "cotizacion",
        sa.Column("numero_consecutivo", sa.String(20), nullable=True, unique=True),
    )
    op.add_column(
        "cotizacion",
        sa.Column("fecha_vencimiento", sa.DateTime(), nullable=True),
    )
    op.add_column(
        "cotizacion",
        sa.Column(
            "descuento",
            sa.Numeric(14, 2),
            nullable=False,
            server_default=sa.text("0.00"),
        ),
    )
    op.alter_column(
        "cotizacion", "fecha",
        new_column_name="fecha_emision",
        existing_type=sa.DateTime(),
    )
    op.alter_column(
        "cotizacion", "subtotal",
        existing_type=sa.Numeric(14, 2),
        type_=sa.Numeric(14, 2),
        existing_nullable=False,
        existing_server_default=sa.text("0.00"),
    )
    op.alter_column(
        "cotizacion", "impuestos",
        existing_type=sa.Numeric(14, 2),
        type_=sa.Numeric(14, 2),
        existing_nullable=False,
        existing_server_default=sa.text("0.00"),
    )
    op.alter_column(
        "cotizacion", "total",
        existing_type=sa.Numeric(14, 2),
        type_=sa.Numeric(14, 2),
        existing_nullable=False,
        existing_server_default=sa.text("0.00"),
    )

    op.add_column(
        "detalle_cotizacion",
        sa.Column("descripcion", sa.Text(), nullable=True),
    )
    op.add_column(
        "detalle_cotizacion",
        sa.Column(
            "descuento",
            sa.Numeric(12, 2),
            nullable=False,
            server_default=sa.text("0.00"),
        ),
    )
    op.alter_column(
        "detalle_cotizacion", "precio_unitario",
        existing_type=sa.Numeric(12, 2),
        type_=sa.Numeric(12, 2),
        existing_nullable=False,
    )
    op.alter_column(
        "detalle_cotizacion", "subtotal",
        existing_type=sa.Numeric(14, 2),
        type_=sa.Numeric(14, 2),
        existing_nullable=False,
    )

    op.create_index("idx_cotizacion_numero", "cotizacion", ["numero_consecutivo"])
    op.create_index("idx_cotizacion_fecha_vencimiento", "cotizacion", ["fecha_vencimiento"])
    op.create_index("idx_detcot_cotizacion", "detalle_cotizacion", ["id_cotizacion"])


def downgrade() -> None:
    op.drop_index("idx_detcot_cotizacion", table_name="detalle_cotizacion")
    op.drop_index("idx_cotizacion_fecha_vencimiento", table_name="cotizacion")
    op.drop_index("idx_cotizacion_numero", table_name="cotizacion")

    op.drop_column("detalle_cotizacion", "descuento")
    op.drop_column("detalle_cotizacion", "descripcion")

    op.alter_column(
        "cotizacion", "fecha_emision",
        new_column_name="fecha",
        existing_type=sa.DateTime(),
    )
    op.drop_column("cotizacion", "descuento")
    op.drop_column("cotizacion", "fecha_vencimiento")
    op.drop_column("cotizacion", "numero_consecutivo")
