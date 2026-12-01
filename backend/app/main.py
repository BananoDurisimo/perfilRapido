"""Punto de entrada de la API de PerfilRápido (FastAPI).

Por ahora solo crea la aplicación para comprobar que el backend arranca (T02).
El manejador global de errores llega en T05 y los routers de cada módulo,
desde T06. La documentación OpenAPI queda disponible en /docs.
"""

from fastapi import FastAPI

app = FastAPI(
    title="PerfilRápido API",
    version="0.1.0",
    description=(
        "API de PerfilRápido: análisis de perfiles de candidatos frente a vacantes "
        "como apoyo al reclutador. La decisión final siempre es humana."
    ),
)
