"""Motor y sesiones de SQLAlchemy (T04).

El motor se crea la primera vez que se pide, para que importar la aplicación
no exija una base de datos (por ejemplo, en pruebas unitarias).
"""

from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.infrastructure.database.config import obtener_database_url


@lru_cache(maxsize=1)
def obtener_engine() -> Engine:
    return create_engine(obtener_database_url(), pool_pre_ping=True)


@lru_cache(maxsize=1)
def _fabrica_sesiones() -> sessionmaker[Session]:
    return sessionmaker(bind=obtener_engine(), expire_on_commit=False)


def obtener_sesion() -> Iterator[Session]:
    """Entrega una sesión por petición y la cierra al terminar."""
    sesion = _fabrica_sesiones()()
    try:
        yield sesion
    finally:
        sesion.close()
