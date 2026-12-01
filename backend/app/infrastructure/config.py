"""Configuración del backend a partir de variables de entorno.

Los secretos nunca se escriben en el código (Constitución, sección 6). En desarrollo se
leen de ``backend/.env`` (ignorado por Git); en producción, del gestor de secretos del
proveedor de despliegue, que los expone como variables de entorno.
"""

import os
from functools import lru_cache
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = BACKEND_DIR / ".env"


def load_env_file(path: Path = ENV_FILE) -> None:
    """Carga ``KEY=valor`` desde un archivo .env sin sobrescribir variables ya definidas.

    Se implementa aquí para no agregar una dependencia solo para esto.
    """
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip().strip('"').strip("'")
        if value:
            os.environ.setdefault(key.strip(), value)


class ConfigurationError(RuntimeError):
    """Falta una variable de entorno obligatoria."""


def require_env(name: str) -> str:
    """Devuelve una variable de entorno obligatoria o falla con un mensaje claro."""
    load_env_file()
    value = os.environ.get(name, "").strip()
    if not value:
        raise ConfigurationError(
            f"Falta la variable de entorno {name}. Defínela en backend/.env "
            "(ver .env.example en la raíz del repositorio)."
        )
    return value


@lru_cache
def get_database_url() -> str:
    """URL de conexión a PostgreSQL para SQLAlchemy con el driver psycopg 3.

    Acepta ``postgresql://...`` y la convierte a ``postgresql+psycopg://...``.
    """
    url = require_env("DATABASE_URL")
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url.removeprefix("postgresql://")
    return url
