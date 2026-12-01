"""Punto de entrada de la API de PerfilRápido (FastAPI).

``create_app`` arma la aplicación: logs, manejadores de errores y, en las siguientes
tareas, los routers de cada módulo. La documentación OpenAPI queda en /docs.
"""

import logging

from fastapi import FastAPI

from app.interfaces.api.errors import register_error_handlers

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"


def configure_logging() -> None:
    """Configura los logs de la aplicación.

    Los mensajes de la aplicación nunca incluyen datos personales (Constitución 3.3);
    cada módulo registra identificadores y códigos, no valores de los candidatos.
    """
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)


def create_app() -> FastAPI:
    """Crea y configura la aplicación FastAPI."""
    configure_logging()
    app = FastAPI(
        title="PerfilRápido API",
        version="0.1.0",
        description=(
            "API de PerfilRápido: análisis de perfiles de candidatos frente a vacantes "
            "como apoyo al reclutador. La decisión final siempre es humana."
        ),
    )
    register_error_handlers(app)
    return app


app = create_app()
