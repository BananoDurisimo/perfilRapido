"""Casos de uso de registro y verificación de candidatos (T06: RF-01 y RF-02).

- Registrar: sin aceptar la política no se crea la cuenta (CP-02). La cuenta queda
  pendiente de verificación con la autorización registrada (fecha y versión) y se
  envía el enlace de verificación (CP-01).
- Verificar: el enlace es de un solo uso y vence; solo un enlace válido activa la cuenta.
- Reenviar: genera un enlace nuevo e invalida los anteriores. Responde igual exista
  o no la cuenta, para no revelar qué correos están registrados.
"""

import logging
from collections.abc import Callable
from dataclasses import dataclass

from app.domain.audit.entities import Operacion, elemento
from app.domain.audit.ports import Auditor
from app.domain.users.entities import (
    VERSION_POLITICA_DATOS,
    VIGENCIA_VERIFICACION,
    EstadoUsuario,
    TipoToken,
    Usuario,
    normalizar_correo,
)
from app.domain.users.errors import EnlaceInvalido, ErrorServicioCorreo, PoliticaNoAceptada
from app.domain.users.ports import (
    EnviadorCorreo,
    GeneradorTokens,
    HasherContrasenas,
    Reloj,
    RepositorioUsuarios,
)

logger = logging.getLogger("perfilrapido.usuarios")


@dataclass(frozen=True)
class DatosRegistro:
    nombre: str
    correo: str
    contrasena: str
    acepta_politica: bool


@dataclass(frozen=True)
class ResultadoRegistro:
    usuario_id: int
    correo_enviado: bool


class ServicioRegistro:
    def __init__(
        self,
        repositorio: RepositorioUsuarios,
        hasher: HasherContrasenas,
        tokens: GeneradorTokens,
        correo: EnviadorCorreo,
        reloj: Reloj,
        construir_enlace: Callable[[str], str],
        auditor: Auditor | None = None,
    ) -> None:
        self._auditor = auditor
        self._repo = repositorio
        self._hasher = hasher
        self._tokens = tokens
        self._correo = correo
        self._reloj = reloj
        self._construir_enlace = construir_enlace

    def registrar(self, datos: DatosRegistro) -> ResultadoRegistro:
        if not datos.acepta_politica:
            raise PoliticaNoAceptada()

        usuario = self._repo.crear_candidato(
            nombre=datos.nombre.strip(),
            correo=normalizar_correo(datos.correo),
            contrasena_hash=self._hasher.hashear(datos.contrasena),
            version_politica=VERSION_POLITICA_DATOS,
        )
        token = self._nuevo_token(usuario.id)
        if self._auditor is not None:
            self._auditor.registrar(usuario.id, Operacion.CREACION, elemento("usuario", usuario.id))
        self._repo.confirmar()
        logger.info("Candidato registrado usuario_id=%s", usuario.id)

        # La cuenta ya quedó creada: si el correo falla, el candidato pide el reenvío.
        return ResultadoRegistro(usuario.id, self._enviar(usuario, token))

    def verificar(self, token: str) -> None:
        registro = self._repo.buscar_token(
            self._tokens.hashear(token), TipoToken.VERIFICACION_CORREO
        )
        if registro is None or not registro.es_valido(self._reloj.ahora()):
            raise EnlaceInvalido()
        if not self._repo.marcar_token_usado(registro.id):
            raise EnlaceInvalido()
        self._repo.activar(registro.usuario_id)
        self._repo.confirmar()
        logger.info("Correo verificado usuario_id=%s", registro.usuario_id)

    def reenviar(self, correo: str) -> None:
        usuario = self._repo.buscar_por_correo(normalizar_correo(correo))
        if usuario is None or usuario.estado != EstadoUsuario.PENDIENTE_VERIFICACION:
            return  # Misma respuesta para no revelar si la cuenta existe.
        self._repo.invalidar_tokens(usuario.id, TipoToken.VERIFICACION_CORREO)
        token = self._nuevo_token(usuario.id)
        self._repo.confirmar()
        if not self._enviar(usuario, token):
            raise ErrorServicioCorreo()

    def _nuevo_token(self, usuario_id: int) -> str:
        token = self._tokens.generar()
        self._repo.guardar_token(
            usuario_id,
            TipoToken.VERIFICACION_CORREO,
            self._tokens.hashear(token),
            self._reloj.ahora() + VIGENCIA_VERIFICACION,
        )
        return token

    def _enviar(self, usuario: Usuario, token: str) -> bool:
        try:
            self._correo.enviar_verificacion(
                usuario.nombre, usuario.correo, self._construir_enlace(token)
            )
        except ErrorServicioCorreo:
            logger.warning("No se pudo enviar el correo de verificación usuario_id=%s", usuario.id)
            return False
        return True
