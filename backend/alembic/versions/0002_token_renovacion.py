"""Permite el tipo de token renovacion_sesion (T07).

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-01
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0002"
down_revision: str | Sequence[str] | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

RESTRICCION = "ck_token_cuenta_tipo_token"


def upgrade() -> None:
    op.drop_constraint(op.f(RESTRICCION), "token_cuenta", type_="check")
    op.create_check_constraint(
        op.f(RESTRICCION),
        "token_cuenta",
        "tipo IN ('verificacion_correo', 'recuperacion_contrasena', 'renovacion_sesion')",
    )


def downgrade() -> None:
    op.execute("DELETE FROM token_cuenta WHERE tipo = 'renovacion_sesion'")
    op.drop_constraint(op.f(RESTRICCION), "token_cuenta", type_="check")
    op.create_check_constraint(
        op.f(RESTRICCION),
        "token_cuenta",
        "tipo IN ('verificacion_correo', 'recuperacion_contrasena')",
    )
