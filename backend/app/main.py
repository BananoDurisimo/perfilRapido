"""Punto de entrada de la API de PerfilRápido (FastAPI).

Registra el formato único de errores y los logs sin datos personales (T05).
Los routers de cada módulo se agregan desde T06. La documentación OpenAPI
queda disponible en /docs.
"""

from fastapi import FastAPI

from app.interfaces.api.errors import configurar_logs, registrar_manejadores

configurar_logs()

app = FastAPI(
    title="PerfilRápido API",
    version="0.1.0",
    description=(
        "API de PerfilRápido: análisis de perfiles de candidatos frente a vacantes "
        "como apoyo al reclutador. La decisión final siempre es humana."
    ),
)
registrar_manejadores(app)
