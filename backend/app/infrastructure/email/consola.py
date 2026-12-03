"""Envío de correos simulado para desarrollo local (sin BREVO_API_KEY).

Escribe el enlace en el log para poder verificar la cuenta sin un servicio real.
No se usa en producción.
"""

import logging

from app.domain.job_applications.entities import Encuentro

logger = logging.getLogger("perfilrapido.correo")


class EnviadorConsola:
    def enviar_verificacion(self, nombre: str, correo: str, enlace: str) -> None:
        logger.info("[desarrollo] Enlace de verificación: %s", enlace)

    def enviar_recuperacion(self, nombre: str, correo: str, enlace: str) -> None:
        logger.info("[desarrollo] Enlace de recuperación: %s", enlace)

    def enviar_no_seleccionado(self, nombre: str, correo: str, cargo: str, enlace: str) -> None:
        logger.info("[desarrollo] Correo de no seleccionado: %s", cargo)

    def enviar_seleccionado(
        self, nombre: str, correo: str, cargo: str, encuentro: Encuentro, enlace: str
    ) -> None:
        logger.info(
            "[desarrollo] Correo de seleccionado: %s, %s %s",
            cargo,
            encuentro.fecha,
            encuentro.hora,
        )
