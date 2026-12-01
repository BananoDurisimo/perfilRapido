"""Configuración de la conexión a PostgreSQL (T04).

La URL se lee de la variable de entorno DATABASE_URL (ver .env.example).
Se acepta el formato que entregan los proveedores (`postgres://` o `postgresql://`)
y se convierte al driver psycopg 3 que usa SQLAlchemy.
"""

import os

from app.entorno import cargar_archivo_env


class DatabaseUrlNoConfigurada(RuntimeError):
    """La variable de entorno DATABASE_URL no está definida."""


def normalizar_url(url: str) -> str:
    """Convierte la URL del proveedor al formato `postgresql+psycopg://`."""
    for prefijo in ("postgres://", "postgresql://"):
        if url.startswith(prefijo):
            return "postgresql+psycopg://" + url.removeprefix(prefijo)
    return url


def obtener_database_url() -> str:
    cargar_archivo_env()
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        raise DatabaseUrlNoConfigurada(
            "Defina DATABASE_URL con la conexión a PostgreSQL (ver .env.example)."
        )
    return normalizar_url(url)
