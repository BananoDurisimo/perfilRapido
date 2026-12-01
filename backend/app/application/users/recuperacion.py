"""Recuperación de contraseña (T08: RF-04).

- Solicitar: envía un enlace de un solo uso que vence en 1 hora. Responde igual exista
  o no el correo, y también si el correo falla, para no revelar qué cuentas existen.
- Restablecer: con un enlace válido cambia la contraseña (Argon2), invalida el enlace
  y cierra todas las sesiones abiertas del usuario.
"""

import logging
from collections.abc import Callable

from app.domain.users.entities import (
    VIGENCIA_RECUPERACION,
    EstadoUsuario,
    TipoToken,
    normalizar_correo,
)
from app.domain.users.errors import EnlaceInvalido, ErrorServicioCorreo
from app.domain.users.ports import (
    EnviadorCorreo,
    GeneradorTokens,
    HasherContrasenas,
    Reloj,
    RepositorioUsuarios,
)

logger = logging.getLogger("perfilrapido.usuarios")


class ServicioRecuperacion:
    def __init__(
        self,
        repositorio: RepositorioUsuarios,
        hasher: HasherContrasenas,
        tokens: GeneradorTokens,
        correo: EnviadorCorreo,
        reloj: Reloj,
        construir_enlace: Callable[[str], str],
    ) -> None:
        self._repo = repositorio
        self._hasher = hasher
        self._tokens = tokens
        self._correo = correo
        self._reloj = reloj
        self._construir_enlace = construir_enlace

    def solicitar(self, correo: str) -> None:
        usuario = self._repo.buscar_por_correo(normalizar_correo(correo))
        if usuario is None or usuario.estado == EstadoUsuario.INACTIVO:
            return

        self._repo.invalidar_tokens(usuario.id, TipoToken.RECUPERACION_CONTRASENA)
        token = self._tokens.generar()
        self._repo.guardar_token(
            usuario.id,
            TipoToken.RECUPERACION_CONTRASENA,
            self._tokens.hashear(token),
            self._reloj.ahora() + VIGENCIA_RECUPERACION,
        )
        self._repo.confirmar()
        try:
            self._correo.enviar_recuperacion(
                usuario.nombre, usuario.correo, self._construir_enlace(token)
            )
        except ErrorServicioCorreo:
            logger.warning("No se pudo enviar el correo de recuperación usuario_id=%s", usuario.id)

    def restablecer(self, token: str, nueva_contrasena: str) -> None:
        registro = self._repo.buscar_token(
            self._tokens.hashear(token), TipoToken.RECUPERACION_CONTRASENA
        )
        if registro is None or not registro.es_valido(self._reloj.ahora()):
            raise EnlaceInvalido()
        if not self._repo.marcar_token_usado(registro.id):
            raise EnlaceInvalido()

        self._repo.actualizar_contrasena(
            registro.usuario_id, self._hasher.hashear(nueva_contrasena)
        )
        # Quien tuviera la contraseña anterior pierde su sesión.
        self._repo.invalidar_tokens(registro.usuario_id, TipoToken.RENOVACION_SESION)
        self._repo.confirmar()
        logger.info("Contraseña restablecida usuario_id=%s", registro.usuario_id)
