"""Envío de correos transaccionales con Brevo (T06).

Constitución 6: Brevo recibe solo el nombre y el correo del destinatario, nunca
datos de la hoja de vida.
"""

import html
import logging
import re

import httpx

from app.domain.users.errors import ErrorServicioCorreo

URL_BREVO = "https://api.brevo.com/v3/smtp/email"

logger = logging.getLogger("perfilrapido.correo")

_CORREO = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")

# Pistas para los rechazos más comunes, según el código HTTP de Brevo.
PISTAS = {
    401: (
        "revise BREVO_API_KEY (debe ser una clave API 'xkeysib-', no la SMTP 'xsmtpsib-') "
        "y, en Brevo > Seguridad > IPs autorizadas, permita la IP del servidor o desactive "
        "el bloqueo"
    ),
    400: "revise que BREVO_REMITENTE sea un remitente verificado en Brevo",
    403: "la cuenta de Brevo no tiene activado el envío de correos transaccionales",
}


def _motivo(respuesta: httpx.Response) -> str:
    """Código y mensaje de error de Brevo, sin direcciones de correo."""
    try:
        cuerpo = respuesta.json()
    except ValueError:
        return "sin detalle"
    codigo = cuerpo.get("code", "?") if isinstance(cuerpo, dict) else "?"
    mensaje = cuerpo.get("message", "") if isinstance(cuerpo, dict) else ""
    return f"{codigo}: {_CORREO.sub('[correo]', str(mensaje))[:300]}"


class EnviadorBrevo:
    def __init__(
        self,
        api_key: str,
        remitente_correo: str,
        remitente_nombre: str = "PerfilRápido",
        cliente: httpx.Client | None = None,
    ) -> None:
        self._api_key = api_key
        self._remitente = {"email": remitente_correo, "name": remitente_nombre}
        self._cliente = cliente or httpx.Client(timeout=10)
        if api_key.startswith("xsmtpsib-"):
            logger.warning(
                "BREVO_API_KEY es una clave SMTP ('xsmtpsib-'): use una clave API ('xkeysib-')."
            )
        if not remitente_correo:
            logger.warning("BREVO_REMITENTE está vacío: Brevo rechazará los correos.")

    def enviar_verificacion(self, nombre: str, correo: str, enlace: str) -> None:
        nombre_html = html.escape(nombre)
        enlace_html = html.escape(enlace, quote=True)
        self._enviar(
            nombre,
            correo,
            asunto="Verifica tu correo en PerfilRápido",
            contenido=(
                f"<p>Hola {nombre_html}:</p>"
                "<p>Para activar tu cuenta en PerfilRápido, abre este enlace. "
                "Vence en 24 horas y solo se puede usar una vez.</p>"
                f'<p><a href="{enlace_html}">Verificar mi correo</a></p>'
                "<p>Si no creaste esta cuenta, ignora este mensaje.</p>"
            ),
        )

    def enviar_recuperacion(self, nombre: str, correo: str, enlace: str) -> None:
        nombre_html = html.escape(nombre)
        enlace_html = html.escape(enlace, quote=True)
        self._enviar(
            nombre,
            correo,
            asunto="Restablece tu contraseña de PerfilRápido",
            contenido=(
                f"<p>Hola {nombre_html}:</p>"
                "<p>Recibimos una solicitud para restablecer tu contraseña. Abre este "
                "enlace para elegir una nueva. Vence en 1 hora y solo se puede usar una vez.</p>"
                f'<p><a href="{enlace_html}">Restablecer mi contraseña</a></p>'
                "<p>Si no la solicitaste, ignora este mensaje: tu contraseña no cambia.</p>"
            ),
        )

    def _enviar(self, nombre: str, correo: str, asunto: str, contenido: str) -> None:
        try:
            respuesta = self._cliente.post(
                URL_BREVO,
                headers={"api-key": self._api_key, "accept": "application/json"},
                json={
                    "sender": self._remitente,
                    "to": [{"email": correo, "name": nombre}],
                    "subject": asunto,
                    "htmlContent": contenido,
                },
            )
            respuesta.raise_for_status()
        except httpx.HTTPStatusError as exc:
            estado = exc.response.status_code
            # El motivo se registra sin direcciones de correo (Constitución 6).
            logger.error(
                "Brevo rechazó el correo: HTTP %s (%s). %s",
                estado,
                _motivo(exc.response),
                PISTAS.get(estado, "Consulte el registro de Brevo."),
            )
            raise ErrorServicioCorreo() from exc
        except httpx.HTTPError as exc:
            logger.error("No se pudo conectar con Brevo: %s", type(exc).__name__)
            raise ErrorServicioCorreo() from exc
