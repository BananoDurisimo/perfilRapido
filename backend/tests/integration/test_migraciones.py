"""Pruebas de la migración inicial (T04).

Necesitan una base PostgreSQL vacía en DATABASE_URL (en la CI, un servicio
PostgreSQL 16). Sin DATABASE_URL se omiten.
"""

import os
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import IntegrityError

from app.infrastructure.database.config import normalizar_url

pytestmark = pytest.mark.skipif(
    not os.environ.get("DATABASE_URL"), reason="Requiere DATABASE_URL con PostgreSQL"
)

TABLAS_ESPERADAS = {
    "rol",
    "usuario",
    "token_cuenta",
    "candidato",
    "autorizacion",
    "vacante",
    "habilidad",
    "habilidad_candidato",
    "requisito_vacante",
    "postulacion",
    "analisis",
    "auditoria",
}


@pytest.fixture(scope="module")
def alembic_config() -> Config:
    return Config(toml_file=str(Path(__file__).parents[2] / "pyproject.toml"))


@pytest.fixture(scope="module")
def engine(alembic_config):
    command.upgrade(alembic_config, "head")
    motor = create_engine(normalizar_url(os.environ["DATABASE_URL"]))
    yield motor
    motor.dispose()
    command.downgrade(alembic_config, "base")


def test_upgrade_crea_todas_las_tablas(engine):
    tablas = set(inspect(engine).get_table_names())

    assert TABLAS_ESPERADAS <= tablas


def test_modelos_y_migracion_coinciden(engine, alembic_config):
    # Falla si los modelos tienen cambios que la migración no recoge.
    command.check(alembic_config)


def test_roles_fijos_cargados(engine):
    with engine.connect() as conexion:
        roles = set(conexion.scalars(text("SELECT nombre FROM rol")))

    assert roles == {"administrador", "reclutador", "candidato"}


def test_postulacion_unica_por_candidato_y_vacante(engine):
    # Datos ficticios (Constitución 7.9).
    with engine.connect() as conexion:
        transaccion = conexion.begin()
        try:
            reclutador = conexion.execute(
                text(
                    "INSERT INTO usuario (nombre, correo, contrasena_hash, rol_id) "
                    "SELECT 'Reclutador Prueba', 'reclutador@ejemplo.test', 'x', id "
                    "FROM rol WHERE nombre = 'reclutador' RETURNING id"
                )
            ).scalar_one()
            usuario = conexion.execute(
                text(
                    "INSERT INTO usuario (nombre, correo, contrasena_hash, rol_id) "
                    "SELECT 'Candidato Prueba', 'candidato@ejemplo.test', 'x', id "
                    "FROM rol WHERE nombre = 'candidato' RETURNING id"
                )
            ).scalar_one()
            candidato = conexion.execute(
                text("INSERT INTO candidato (usuario_id) VALUES (:u) RETURNING id"),
                {"u": usuario},
            ).scalar_one()
            vacante = conexion.execute(
                text(
                    "INSERT INTO vacante (reclutador_id, cargo, descripcion) "
                    "VALUES (:r, 'Analista', 'Vacante ficticia') RETURNING id"
                ),
                {"r": reclutador},
            ).scalar_one()
            insertar = text("INSERT INTO postulacion (candidato_id, vacante_id) VALUES (:c, :v)")
            conexion.execute(insertar, {"c": candidato, "v": vacante})

            with pytest.raises(IntegrityError):
                conexion.execute(insertar, {"c": candidato, "v": vacante})
        finally:
            transaccion.rollback()


def test_estado_invalido_es_rechazado(engine):
    with engine.connect() as conexion, conexion.begin() as transaccion:
        with pytest.raises(IntegrityError):
            conexion.execute(text("INSERT INTO rol (nombre) VALUES ('superusuario')"))
        transaccion.rollback()
