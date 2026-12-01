"""Motor y sesiones de base de datos.

Todas las consultas pasan por el ORM, que usa consultas parametrizadas (Constitución,
sección 6: prevención de inyección SQL).
"""

from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.infrastructure.config import get_database_url


@lru_cache
def get_engine() -> Engine:
    """Crea el motor una sola vez, al primer uso (no al importar el módulo)."""
    return create_engine(get_database_url(), pool_pre_ping=True)


@lru_cache
def get_session_factory() -> sessionmaker[Session]:
    """Fábrica de sesiones ligada al motor."""
    return sessionmaker(bind=get_engine(), autoflush=False, expire_on_commit=False)


def get_session() -> Iterator[Session]:
    """Dependencia de FastAPI: abre una sesión por petición y la cierra al terminar."""
    session = get_session_factory()()
    try:
        yield session
    finally:
        session.close()
