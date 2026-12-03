"""Contenido en dos idiomas y novedades de las postulaciones (RF-07, RF-12 y RF-13).

- vacante.traducciones: textos de la oferta en español e inglés.
- analisis.traduccion_en: versión en inglés del análisis.
- postulacion.cambio_visto y fecha_cambio_estado: aviso al candidato cuando cambia el
  estado. Las postulaciones anteriores quedan como vistas.

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-03
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "0005"
down_revision: str | Sequence[str] | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("vacante", sa.Column("traducciones", JSONB(none_as_null=True), nullable=True))
    op.add_column("analisis", sa.Column("traduccion_en", JSONB(none_as_null=True), nullable=True))
    op.add_column(
        "postulacion",
        sa.Column("cambio_visto", sa.Boolean(), server_default=sa.true(), nullable=False),
    )
    op.add_column(
        "postulacion",
        sa.Column("fecha_cambio_estado", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("postulacion", "fecha_cambio_estado")
    op.drop_column("postulacion", "cambio_visto")
    op.drop_column("analisis", "traduccion_en")
    op.drop_column("vacante", "traducciones")
