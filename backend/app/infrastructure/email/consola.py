"""Envío de correos simulado para desarrollo local (sin BREVO_API_KEY).

Escribe el enlace en el log para poder verificar la cuenta sin un servicio real.
No se usa en producción.
"""

import logging

logger = logging.getLogger("perfilrapido.correo")


class EnviadorConsola:
    def enviar_verificacion(self, nombre: str, correo: str, enlace: str) -> None:
        logger.info("[desarrollo] Enlace de verificación: %s", enlace)

    def enviar_recuperacion(self, nombre: str, correo: str, enlace: str) -> None:
        logger.info("[desarrollo] Enlace de recuperación: %s", enlace)
