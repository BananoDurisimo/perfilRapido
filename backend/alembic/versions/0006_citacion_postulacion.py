"""Citación del candidato seleccionado guardada con la postulación (RF-12, RF-15).

Son los mismos datos del correo (dirección, fecha, hora y teléfono) para que el candidato
los consulte en «Mis postulaciones». Las selecciones anteriores no los tienen.

Revision ID: 0006
Revises: 0005
Create Date: 2026-12-04
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0006"
down_revision: str | Sequence[str] | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("postulacion", sa.Column("citacion_direccion", sa.String(200), nullable=True))
    op.add_column("postulacion", sa.Column("citacion_fecha", sa.Date(), nullable=True))
    op.add_column("postulacion", sa.Column("citacion_hora", sa.Time(), nullable=True))
    op.add_column("postulacion", sa.Column("citacion_telefono", sa.String(30), nullable=True))


def downgrade() -> None:
    for columna in ("citacion_telefono", "citacion_hora", "citacion_fecha", "citacion_direccion"):
        op.drop_column("postulacion", columna)
