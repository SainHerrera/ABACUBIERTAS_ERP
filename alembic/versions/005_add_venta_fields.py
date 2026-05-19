"""add venta fields and detalle_orden_venta

Revision ID: 005
Revises: 004
Create Date: 2026-05-18 00:00:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "005"
down_revision: Union[str, None] = "004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "orden_venta",
        sa.Column("numero_orden", sa.String(20), nullable=True, unique=True),
    )
    op.alter_column(
        "orden_venta", "fecha",
        new_column_name="fecha_venta",
        existing_type=sa.DateTime(),
    )
    op.create_index("idx_venta_numero", "orden_venta", ["numero_orden"])

    op.create_table(
        "detalle_orden_venta",
        sa.Column("id_detalle_venta", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id_orden_venta", sa.Integer(), nullable=False),
        sa.Column("id_producto", sa.Integer(), nullable=False),
        sa.Column("descripcion", sa.Text(), nullable=True),
        sa.Column("cantidad", sa.Integer(), nullable=False, server_default=sa.text("1")),
        sa.Column("precio_unitario", sa.Numeric(12, 2), nullable=False),
        sa.Column("descuento", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0.00")),
        sa.Column("subtotal", sa.Numeric(14, 2), nullable=False),
        sa.PrimaryKeyConstraint("id_detalle_venta"),
        sa.ForeignKeyConstraint(["id_orden_venta"], ["orden_venta.id_orden_venta"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["id_producto"], ["producto.id_producto"], ondelete="RESTRICT"),
    )
    op.create_index("idx_detventa_orden", "detalle_orden_venta", ["id_orden_venta"])
    op.create_index("idx_detventa_producto", "detalle_orden_venta", ["id_producto"])


def downgrade() -> None:
    op.drop_index("idx_detventa_producto", table_name="detalle_orden_venta")
    op.drop_index("idx_detventa_orden", table_name="detalle_orden_venta")
    op.drop_table("detalle_orden_venta")

    op.drop_index("idx_venta_numero", table_name="orden_venta")
    op.alter_column(
        "orden_venta", "fecha_venta",
        new_column_name="fecha",
        existing_type=sa.DateTime(),
    )
    op.drop_column("orden_venta", "numero_orden")
