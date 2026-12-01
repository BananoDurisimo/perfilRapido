"""Configuración común de las pruebas de integración."""

import pytest

from app.interfaces.api.dependencies import obtener_limitadores
from app.main import app


@pytest.fixture(autouse=True)
def limitadores_nuevos():
    """Cada prueba empieza sin intentos acumulados (todas llegan desde la misma IP)."""
    obtener_limitadores.cache_clear()
    app.dependency_overrides.pop(obtener_limitadores, None)
    yield
    obtener_limitadores.cache_clear()
