"""Esquema inicial de PerfilRápido y roles fijos (T04).

Revision ID: 0001
Revises:
Create Date: 2026-12-01
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _estado(tabla: str, nombre: str, *valores: str) -> sa.Enum:
    """Texto con restricción CHECK, con el mismo nombre que genera la convención de los modelos."""
    return sa.Enum(
        *valores,
        name=op.f(f"ck_{tabla}_{nombre}"),
        native_enum=False,
        create_constraint=True,
        length=30,
    )


def _ahora(nombre: str) -> sa.Column:
    return sa.Column(
        nombre, sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
    )


def upgrade() -> None:
    rol = op.create_table(
        "rol",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column(
            "nombre",
            _estado("rol", "nombre_rol", "administrador", "reclutador", "candidato"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_rol")),
        sa.UniqueConstraint("nombre", name=op.f("uq_rol_nombre")),
    )

    op.create_table(
        "habilidad",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=100), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_habilidad")),
        sa.UniqueConstraint("nombre", name=op.f("uq_habilidad_nombre")),
    )

    op.create_table(
        "usuario",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=150), nullable=False),
        sa.Column("correo", sa.String(length=254), nullable=False),
        sa.Column("contrasena_hash", sa.String(length=255), nullable=False),
        sa.Column("rol_id", sa.Integer(), nullable=False),
        sa.Column(
            "estado",
            _estado("usuario", "estado_usuario", "pendiente_verificacion", "activo", "inactivo"),
            server_default="pendiente_verificacion",
            nullable=False,
        ),
        sa.Column("correo_verificado", sa.Boolean(), server_default="false", nullable=False),
        _ahora("fecha_creacion"),
        sa.ForeignKeyConstraint(
            ["rol_id"], ["rol.id"], name=op.f("fk_usuario_rol_id_rol"), ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_usuario")),
        sa.UniqueConstraint("correo", name=op.f("uq_usuario_correo")),
    )
    op.create_index(op.f("ix_usuario_rol_id"), "usuario", ["rol_id"])

    op.create_table(
        "token_cuenta",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("usuario_id", sa.Integer(), nullable=False),
        sa.Column(
            "tipo",
            _estado("token_cuenta", "tipo_token", "verificacion_correo", "recuperacion_contrasena"),
            nullable=False,
        ),
        sa.Column("token_hash", sa.String(length=255), nullable=False),
        sa.Column("fecha_vencimiento", sa.DateTime(timezone=True), nullable=False),
        sa.Column("usado", sa.Boolean(), server_default="false", nullable=False),
        sa.ForeignKeyConstraint(
            ["usuario_id"],
            ["usuario.id"],
            name=op.f("fk_token_cuenta_usuario_id_usuario"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_token_cuenta")),
        sa.UniqueConstraint("token_hash", name=op.f("uq_token_cuenta_token_hash")),
    )
    op.create_index(op.f("ix_token_cuenta_usuario_id"), "token_cuenta", ["usuario_id"])

    op.create_table(
        "candidato",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("usuario_id", sa.Integer(), nullable=False),
        sa.Column("telefono", sa.String(length=30), nullable=True),
        sa.Column("formacion", sa.Text(), nullable=True),
        sa.Column("experiencia", sa.Text(), nullable=True),
        sa.Column("requiere_revision", sa.Boolean(), server_default="false", nullable=False),
        _ahora("fecha_ultima_actividad"),
        sa.ForeignKeyConstraint(
            ["usuario_id"],
            ["usuario.id"],
            name=op.f("fk_candidato_usuario_id_usuario"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_candidato")),
        sa.UniqueConstraint("usuario_id", name=op.f("uq_candidato_usuario_id")),
    )

    op.create_table(
        "autorizacion",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("candidato_id", sa.Integer(), nullable=False),
        _ahora("fecha"),
        sa.Column("version_politica", sa.String(length=20), nullable=False),
        sa.ForeignKeyConstraint(
            ["candidato_id"],
            ["candidato.id"],
            name=op.f("fk_autorizacion_candidato_id_candidato"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_autorizacion")),
    )
    op.create_index(op.f("ix_autorizacion_candidato_id"), "autorizacion", ["candidato_id"])

    op.create_table(
        "habilidad_candidato",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("candidato_id", sa.Integer(), nullable=False),
        sa.Column("habilidad_id", sa.Integer(), nullable=False),
        sa.Column("nivel", sa.String(length=30), nullable=True),
        sa.ForeignKeyConstraint(
            ["candidato_id"],
            ["candidato.id"],
            name=op.f("fk_habilidad_candidato_candidato_id_candidato"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["habilidad_id"],
            ["habilidad.id"],
            name=op.f("fk_habilidad_candidato_habilidad_id_habilidad"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_habilidad_candidato")),
        sa.UniqueConstraint(
            "candidato_id",
            "habilidad_id",
            name=op.f("uq_habilidad_candidato_candidato_id_habilidad_id"),
        ),
    )
    op.create_index(
        op.f("ix_habilidad_candidato_habilidad_id"), "habilidad_candidato", ["habilidad_id"]
    )

    op.create_table(
        "vacante",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("reclutador_id", sa.Integer(), nullable=False),
        sa.Column("cargo", sa.String(length=150), nullable=False),
        sa.Column("descripcion", sa.Text(), nullable=False),
        sa.Column("formacion_requerida", sa.Text(), nullable=True),
        sa.Column("experiencia_requerida", sa.Text(), nullable=True),
        sa.Column(
            "estado",
            _estado("vacante", "estado_vacante", "borrador", "publicada", "cerrada"),
            server_default="borrador",
            nullable=False,
        ),
        _ahora("fecha_creacion"),
        sa.ForeignKeyConstraint(
            ["reclutador_id"],
            ["usuario.id"],
            name=op.f("fk_vacante_reclutador_id_usuario"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_vacante")),
    )
    op.create_index(op.f("ix_vacante_estado"), "vacante", ["estado"])
    op.create_index(op.f("ix_vacante_reclutador_id"), "vacante", ["reclutador_id"])

    op.create_table(
        "requisito_vacante",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("vacante_id", sa.Integer(), nullable=False),
        sa.Column("habilidad_id", sa.Integer(), nullable=False),
        sa.Column("nivel", sa.String(length=30), nullable=True),
        sa.ForeignKeyConstraint(
            ["habilidad_id"],
            ["habilidad.id"],
            name=op.f("fk_requisito_vacante_habilidad_id_habilidad"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["vacante_id"],
            ["vacante.id"],
            name=op.f("fk_requisito_vacante_vacante_id_vacante"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_requisito_vacante")),
        sa.UniqueConstraint(
            "vacante_id",
            "habilidad_id",
            name=op.f("uq_requisito_vacante_vacante_id_habilidad_id"),
        ),
    )
    op.create_index(
        op.f("ix_requisito_vacante_habilidad_id"), "requisito_vacante", ["habilidad_id"]
    )

    op.create_table(
        "postulacion",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("candidato_id", sa.Integer(), nullable=False),
        sa.Column("vacante_id", sa.Integer(), nullable=False),
        sa.Column(
            "estado",
            _estado(
                "postulacion",
                "estado_postulacion", "recibida", "en_revision", "seleccionada", "no_seleccionada"
            ),
            server_default="recibida",
            nullable=False,
        ),
        _ahora("fecha"),
        sa.ForeignKeyConstraint(
            ["candidato_id"],
            ["candidato.id"],
            name=op.f("fk_postulacion_candidato_id_candidato"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["vacante_id"],
            ["vacante.id"],
            name=op.f("fk_postulacion_vacante_id_vacante"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_postulacion")),
        sa.UniqueConstraint(
            "candidato_id", "vacante_id", name=op.f("uq_postulacion_candidato_id_vacante_id")
        ),
    )
    op.create_index(op.f("ix_postulacion_vacante_id"), "postulacion", ["vacante_id"])

    op.create_table(
        "analisis",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("postulacion_id", sa.Integer(), nullable=False),
        sa.Column(
            "nivel_coincidencia",
            _estado("analisis", "nivel_coincidencia", "alto", "medio", "bajo"),
            nullable=True,
        ),
        sa.Column("resumen", sa.Text(), nullable=True),
        sa.Column(
            "habilidades_detectadas", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
        sa.Column("explicacion", sa.Text(), nullable=True),
        sa.Column(
            "estado",
            _estado("analisis", "estado_analisis", "pendiente", "en_procesamiento", "completado", "error"),
            server_default="pendiente",
            nullable=False,
        ),
        _ahora("fecha_actualizacion"),
        sa.ForeignKeyConstraint(
            ["postulacion_id"],
            ["postulacion.id"],
            name=op.f("fk_analisis_postulacion_id_postulacion"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_analisis")),
        sa.UniqueConstraint("postulacion_id", name=op.f("uq_analisis_postulacion_id")),
    )

    op.create_table(
        "auditoria",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("usuario_id", sa.Integer(), nullable=True),
        sa.Column("operacion", sa.String(length=50), nullable=False),
        _ahora("fecha"),
        sa.Column("elemento_afectado", sa.String(length=100), nullable=False),
        sa.ForeignKeyConstraint(
            ["usuario_id"],
            ["usuario.id"],
            name=op.f("fk_auditoria_usuario_id_usuario"),
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_auditoria")),
    )
    op.create_index(op.f("ix_auditoria_usuario_id"), "auditoria", ["usuario_id"])

    # Roles fijos (PROJECT_SPEC.md RF-05): no se configuran desde la aplicación.
    op.bulk_insert(
        rol,
        [{"nombre": "administrador"}, {"nombre": "reclutador"}, {"nombre": "candidato"}],
    )


def downgrade() -> None:
    for tabla in (
        "auditoria",
        "analisis",
        "postulacion",
        "requisito_vacante",
        "vacante",
        "habilidad_candidato",
        "autorizacion",
        "candidato",
        "token_cuenta",
        "usuario",
        "habilidad",
        "rol",
    ):
        op.drop_table(tabla)
