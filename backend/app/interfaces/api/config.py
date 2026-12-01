"""Configuración de la API leída de variables de entorno (ver .env.example)."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Configuracion:
    # URL pública del frontend: el enlace de verificación apunta a su página.
    url_frontend: str
    # Sin BREVO_API_KEY los correos se escriben en el log (solo desarrollo).
    brevo_api_key: str
    brevo_remitente: str


def leer_configuracion() -> Configuracion:
    return Configuracion(
        url_frontend=os.environ.get("FRONTEND_URL", "http://localhost:3000").rstrip("/"),
        brevo_api_key=os.environ.get("BREVO_API_KEY", "").strip(),
        brevo_remitente=os.environ.get("BREVO_REMITENTE", "").strip(),
    )
