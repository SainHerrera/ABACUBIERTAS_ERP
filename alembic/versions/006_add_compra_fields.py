"""add compra fields and detalle columns

Revision ID: 006
Revises: 005
Create Date: 2026-05-18 00:00:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "006"
down_revision: Union[str, None] = "005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "orden_compra",
        sa.Column("numero_orden", sa.String(20), nullable=True, unique=True),
    )
    op.create_index("idx_compra_numero", "orden_compra", ["numero_orden"])

    op.add_column(
        "detalle_orden_compra",
        sa.Column("descripcion", sa.Text(), nullable=True),
    )
    op.add_column(
        "detalle_orden_compra",
        sa.Column(
            "descuento",
            sa.Numeric(12, 2),
            nullable=False,
            server_default=sa.text("0.00"),
        ),
    )
    op.alter_column(
        "detalle_orden_compra", "precio_unitario",
        new_column_name="costo_unitario",
        existing_type=sa.Numeric(12, 2),
    )
    op.create_index("idx_detcompra_orden", "detalle_orden_compra", ["id_orden_compra"])


def downgrade() -> None:
    op.drop_index("idx_detcompra_orden", table_name="detalle_orden_compra")
    op.alter_column(
        "detalle_orden_compra", "costo_unitario",
        new_column_name="precio_unitario",
        existing_type=sa.Numeric(12, 2),
    )
    op.drop_column("detalle_orden_compra", "descuento")
    op.drop_column("detalle_orden_compra", "descripcion")

    op.drop_index("idx_compra_numero", table_name="orden_compra")
    op.drop_column("orden_compra", "numero_orden")
