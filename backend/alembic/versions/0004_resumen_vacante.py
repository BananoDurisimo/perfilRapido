"""Resumen de la oferta en la vacante: salario, contrato, jornada y modalidad (RF-06).

Las columnas son opcionales: las vacantes anteriores quedan sin estos datos hasta que
el reclutador las edite.

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-02
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0004"
down_revision: str | Sequence[str] | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _enum(nombre: str, *valores: str) -> sa.Enum:
    return sa.Enum(*valores, name=nombre, native_enum=False, create_constraint=True, length=30)


COLUMNAS = {
    "tipo_contrato": _enum(
        "tipo_contrato",
        "termino_indefinido",
        "termino_fijo",
        "obra_o_labor",
        "prestacion_de_servicios",
        "aprendizaje",
    ),
    "jornada": _enum("jornada", "tiempo_completo", "medio_tiempo", "por_horas"),
    "modalidad": _enum("modalidad", "presencial", "hibrido", "remoto"),
}


def upgrade() -> None:
    op.add_column("vacante", sa.Column("salario", sa.String(100), nullable=True))
    for nombre, tipo in COLUMNAS.items():
        op.add_column("vacante", sa.Column(nombre, tipo, nullable=True))


def downgrade() -> None:
    for nombre in reversed(COLUMNAS):
        op.drop_column("vacante", nombre)
    op.drop_column("vacante", "salario")
