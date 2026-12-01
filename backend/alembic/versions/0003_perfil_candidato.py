"""Certificaciones y fecha de carga de la hoja de vida del candidato (T12).

RF-09 estructura formación, experiencia, certificaciones y habilidades; la tabla no
tenía dónde guardar las certificaciones. La fecha de carga indica que la hoja de
vida ya se procesó (requisito para postularse, RN-05).

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-01
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | Sequence[str] | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("candidato", sa.Column("certificaciones", sa.Text(), nullable=True))
    op.add_column(
        "candidato",
        sa.Column("fecha_carga_hoja_de_vida", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("candidato", "fecha_carga_hoja_de_vida")
    op.drop_column("candidato", "certificaciones")
