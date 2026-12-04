"""Punto de entrada de la API de PerfilRápido (FastAPI).

Registra el formato único de errores y los logs sin datos personales (T05) y
los routers de cada módulo: autenticación (T06-T08), administración de
usuarios (T09), vacantes (T10) y candidatos (T11+). La documentación OpenAPI queda en /docs.
"""

from fastapi import FastAPI

from app.interfaces.api.errors import configurar_logs, registrar_manejadores
from app.interfaces.api.routers import (
    auditoria,
    auth,
    candidatos,
    postulaciones,
    usuarios,
    vacantes,
)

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
app.include_router(auth.router)
app.include_router(usuarios.router)
app.include_router(vacantes.router_reclutador)
app.include_router(vacantes.router_publico)
app.include_router(candidatos.router)
app.include_router(postulaciones.router_candidato)
app.include_router(postulaciones.router_reclutador)
app.include_router(auditoria.router)


@app.get("/salud", include_in_schema=False)
def salud() -> dict[str, str]:
    """Chequeo de salud de Render: liviano, sin generar el esquema OpenAPI."""
    return {"estado": "ok"}
