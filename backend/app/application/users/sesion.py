"""Casos de uso de inicio de sesión, renovación y cierre (T07: RF-03).

- Iniciar sesión: credenciales incorrectas → mismo error exista o no el correo
  (CP-04). Con la contraseña correcta, una cuenta sin verificar no ingresa (CP-03)
  ni una inactiva. Al candidato se le actualiza fecha_ultima_actividad.
- Renovar: el token de renovación se rota en cada uso. Si llega uno ya usado, se
  asume robo y se revocan todas las sesiones del usuario.
- Cerrar sesión: revoca el token de renovación.
"""

import logging
import secrets

from app.domain.users.entities import (
    VIGENCIA_ACCESO,
    VIGENCIA_RENOVACION,
    EstadoUsuario,
    NombreRol,
    ParTokens,
    TipoToken,
    Usuario,
    normalizar_correo,
)
from app.domain.users.errors import (
    CorreoNoVerificado,
    CredencialesInvalidas,
    CuentaInactiva,
    SesionInvalida,
)
from app.domain.users.ports import (
    EmisorTokensAcceso,
    GeneradorTokens,
    HasherContrasenas,
    Reloj,
    RepositorioUsuarios,
)

logger = logging.getLogger("perfilrapido.usuarios")

# Hash de una contraseña aleatoria, creado una sola vez: si el correo no existe se
# verifica contra él, para que la respuesta tarde lo mismo y no revele qué correos
# están registrados.
_hash_ficticio: str | None = None


def _obtener_hash_ficticio(hasher: HasherContrasenas) -> str:
    global _hash_ficticio
    if _hash_ficticio is None:
        _hash_ficticio = hasher.hashear(secrets.token_urlsafe(16))
    return _hash_ficticio


class ServicioSesion:
    def __init__(
        self,
        repositorio: RepositorioUsuarios,
        hasher: HasherContrasenas,
        tokens: GeneradorTokens,
        emisor: EmisorTokensAcceso,
        reloj: Reloj,
    ) -> None:
        self._repo = repositorio
        self._hasher = hasher
        self._tokens = tokens
        self._emisor = emisor
        self._reloj = reloj

    def iniciar_sesion(self, correo: str, contrasena: str) -> tuple[Usuario, ParTokens]:
        usuario = self._repo.buscar_por_correo(normalizar_correo(correo))
        if usuario is None:
            self._hasher.verificar(_obtener_hash_ficticio(self._hasher), contrasena)
            raise CredencialesInvalidas()
        if not self._hasher.verificar(self._repo.obtener_hash_contrasena(usuario.id), contrasena):
            raise CredencialesInvalidas()

        # Solo después de la contraseña correcta se informa el estado de la cuenta.
        if usuario.estado == EstadoUsuario.INACTIVO:
            raise CuentaInactiva()
        if not usuario.puede_ingresar():
            raise CorreoNoVerificado()

        ahora = self._reloj.ahora()
        if usuario.rol == NombreRol.CANDIDATO:
            self._repo.registrar_actividad_candidato(usuario.id, ahora)
        par = self._emitir_par(usuario)
        self._repo.confirmar()
        logger.info("Inicio de sesión usuario_id=%s rol=%s", usuario.id, usuario.rol)
        return usuario, par

    def renovar(self, token_renovacion: str) -> tuple[Usuario, ParTokens]:
        registro = self._repo.buscar_token(
            self._tokens.hashear(token_renovacion), TipoToken.RENOVACION_SESION
        )
        if registro is None:
            raise SesionInvalida()
        if registro.usado or not self._repo.marcar_token_usado(registro.id):
            # Reutilización de un token ya rotado: se revocan todas las sesiones.
            self._repo.invalidar_tokens(registro.usuario_id, TipoToken.RENOVACION_SESION)
            self._repo.confirmar()
            logger.warning("Token de renovación reutilizado usuario_id=%s", registro.usuario_id)
            raise SesionInvalida()
        if self._reloj.ahora() >= registro.fecha_vencimiento:
            self._repo.confirmar()
            raise SesionInvalida()

        usuario = self._repo.buscar_por_id(registro.usuario_id)
        if usuario is None or not usuario.puede_ingresar():
            self._repo.confirmar()
            raise SesionInvalida()
        par = self._emitir_par(usuario)
        self._repo.confirmar()
        return usuario, par

    def cerrar_sesion(self, token_renovacion: str) -> None:
        registro = self._repo.buscar_token(
            self._tokens.hashear(token_renovacion), TipoToken.RENOVACION_SESION
        )
        if registro is not None:
            self._repo.marcar_token_usado(registro.id)
            self._repo.confirmar()

    def _emitir_par(self, usuario: Usuario) -> ParTokens:
        ahora = self._reloj.ahora()
        renovacion = self._tokens.generar()
        self._repo.guardar_token(
            usuario.id,
            TipoToken.RENOVACION_SESION,
            self._tokens.hashear(renovacion),
            ahora + VIGENCIA_RENOVACION,
        )
        return ParTokens(
            acceso=self._emisor.emitir(usuario, ahora),
            renovacion=renovacion,
            acceso_expira_en=int(VIGENCIA_ACCESO.total_seconds()),
        )
