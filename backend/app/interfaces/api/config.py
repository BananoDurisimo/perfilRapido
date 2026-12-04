"""Configuración de la API leída de variables de entorno (ver .env.example)."""

import logging
import os
import secrets
from dataclasses import dataclass

from app.entorno import cargar_archivo_env

logger = logging.getLogger("perfilrapido.config")


@dataclass(frozen=True)
class Configuracion:
    # URL pública del frontend: el enlace de verificación apunta a su página.
    url_frontend: str
    # Sin BREVO_API_KEY los correos se escriben en el log (solo desarrollo).
    brevo_api_key: str
    brevo_remitente: str
    # Clave para firmar los JWT (mínimo 32 caracteres).
    jwt_secret: str
    # Proveedor de IA (Anthropic). Sin clave, los análisis quedan con error reintentable.
    anthropic_api_key: str = ""
    modelo_claude: str = "claude-haiku-5-5"
    # Solo pruebas de extremo a extremo (T26): IA y correo simulados.
    proveedor_ia: str = "claude"
    correo_simulado_archivo: str = ""
    # Clave compartida con Next.js: solo con ella se acepta la IP del navegador que envía.
    clave_proxy: str = ""


def leer_configuracion() -> Configuracion:
    cargar_archivo_env()
    return Configuracion(
        url_frontend=_con_esquema(os.environ.get("FRONTEND_URL", "http://localhost:3000")),
        brevo_api_key=os.environ.get("BREVO_API_KEY", "").strip(),
        brevo_remitente=os.environ.get("BREVO_REMITENTE", "").strip(),
        jwt_secret=_clave_jwt(),
        anthropic_api_key=os.environ.get("ANTHROPIC_API_KEY", "").strip(),
        modelo_claude=os.environ.get("MODELO_CLAUDE", "").strip() or "claude-haiku-5-5",
        proveedor_ia=os.environ.get("PROVEEDOR_IA", "claude").strip().lower(),
        correo_simulado_archivo=os.environ.get("CORREO_SIMULADO_ARCHIVO", "").strip(),
        clave_proxy=os.environ.get("CLAVE_PROXY", "").strip(),
    )


def _con_esquema(url: str) -> str:
    """Acepta "app.onrender.com" o "https://app.onrender.com" (los enlaces van por HTTPS)."""
    url = url.strip().rstrip("/")
    return url if "://" in url else f"https://{url}"


def _clave_jwt() -> str:
    clave = os.environ.get("JWT_SECRET_KEY", "").strip()
    if clave:
        return clave
    # Solo para desarrollo: sin clave fija, las sesiones se pierden al reiniciar.
    logger.warning("JWT_SECRET_KEY no está definida: se usa una clave temporal.")
    return secrets.token_urlsafe(48)
