"""Configuración común de las pruebas de integración.

Las fixtures que tocan la base solo funcionan con DATABASE_URL (PostgreSQL en la CI).
"""

import os
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.interfaces.api.dependencies import obtener_limitadores
from app.main import app

CONTRASENA = "clave-segura-123"
HAY_BASE = bool(os.environ.get("DATABASE_URL"))
requiere_base = pytest.mark.skipif(not HAY_BASE, reason="Requiere DATABASE_URL con PostgreSQL")


@pytest.fixture(autouse=True)
def limitadores_nuevos():
    """Cada prueba empieza sin intentos acumulados (todas llegan desde la misma IP)."""
    obtener_limitadores.cache_clear()
    app.dependency_overrides.pop(obtener_limitadores, None)
    yield
    obtener_limitadores.cache_clear()


@pytest.fixture(scope="module")
def base_migrada():
    """Base con todas las migraciones durante el módulo; se deja vacía al final."""
    from app.infrastructure.database.session import obtener_engine

    config = Config(toml_file=str(Path(__file__).parents[2] / "pyproject.toml"))
    command.upgrade(config, "head")
    yield obtener_engine()
    obtener_engine().dispose()
    command.downgrade(config, "base")


@pytest.fixture(scope="module")
def hash_de_prueba():
    from app.infrastructure.security.contrasenas import HasherArgon2

    return HasherArgon2().hashear(CONTRASENA)


@pytest.fixture
def crear_cuenta(base_migrada, hash_de_prueba):
    """Inserta un usuario ficticio con el rol y el estado indicados; devuelve su id."""

    def _crear(correo: str, rol: str = "candidato", estado: str = "activo") -> int:
        with base_migrada.begin() as conexion:
            usuario_id = conexion.execute(
                text(
                    "INSERT INTO usuario (nombre, correo, contrasena_hash, rol_id, estado, "
                    "correo_verificado) SELECT 'Usuario Prueba', :correo, :hash, id, :estado, "
                    ":verificado FROM rol WHERE nombre = :rol RETURNING id"
                ),
                {
                    "correo": correo,
                    "hash": hash_de_prueba,
                    "estado": estado,
                    "verificado": estado == "activo",
                    "rol": rol,
                },
            ).scalar_one()
            if rol == "candidato":
                conexion.execute(
                    text("INSERT INTO candidato (usuario_id) VALUES (:u)"), {"u": usuario_id}
                )
        return usuario_id

    return _crear


@pytest.fixture
def cliente():
    return TestClient(app)


@pytest.fixture
def autenticar(cliente):
    """Inicia sesión y devuelve la cabecera Authorization lista para usar."""

    def _autenticar(correo: str, contrasena: str = CONTRASENA) -> dict[str, str]:
        respuesta = cliente.post("/auth/login", json={"correo": correo, "contrasena": contrasena})
        assert respuesta.status_code == 200, respuesta.text
        return {"Authorization": f"Bearer {respuesta.json()['token_acceso']}"}

    return _autenticar
