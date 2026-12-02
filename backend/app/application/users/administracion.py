"""Administración de usuarios internos y cuentas (T09: RF-05).

Reglas:

- Los roles son fijos (RF-05): el administrador crea y modifica administradores y
  reclutadores; las cuentas de candidato solo se desactivan o reactivan.
- Un administrador no puede desactivarse ni quitarse el rol a sí mismo, para que el
  sistema nunca quede sin quien lo administre.
- Desactivar una cuenta cierra todas sus sesiones.
- Eliminar una cuenta la borra con sus datos (por ejemplo, registros que nunca
  verificaron el correo). No se elimina la propia cuenta ni la de un reclutador con
  vacantes: esa se desactiva, para no perder las vacantes y sus postulaciones.
"""

import logging
from dataclasses import dataclass

from app.domain.audit.entities import Operacion, elemento
from app.domain.audit.ports import Auditor
from app.domain.users.entities import (
    EstadoUsuario,
    NombreRol,
    TipoToken,
    Usuario,
    normalizar_correo,
)
from app.domain.users.errors import OperacionNoPermitida, UsuarioNoEncontrado
from app.domain.users.ports import HasherContrasenas, RepositorioUsuarios

logger = logging.getLogger("perfilrapido.usuarios")

ROLES_INTERNOS = (NombreRol.ADMINISTRADOR, NombreRol.RECLUTADOR)


@dataclass(frozen=True)
class CambiosUsuario:
    nombre: str | None = None
    correo: str | None = None
    rol: NombreRol | None = None
    contrasena: str | None = None


class ServicioAdministracionUsuarios:
    def __init__(
        self,
        repositorio: RepositorioUsuarios,
        hasher: HasherContrasenas,
        auditor: Auditor | None = None,
    ) -> None:
        self._repo = repositorio
        self._hasher = hasher
        self._auditor = auditor

    def _auditar(self, administrador: Usuario, operacion: Operacion, usuario_id: int) -> None:
        if self._auditor is not None:
            self._auditor.registrar(administrador.id, operacion, elemento("usuario", usuario_id))

    def listar(
        self, rol: NombreRol | None = None, estado: EstadoUsuario | None = None
    ) -> list[Usuario]:
        return self._repo.listar(rol, estado)

    def crear_interno(
        self, administrador: Usuario, nombre: str, correo: str, contrasena: str, rol: NombreRol
    ) -> Usuario:
        self._exigir_rol_interno(rol)
        usuario = self._repo.crear_interno(
            nombre.strip(), normalizar_correo(correo), self._hasher.hashear(contrasena), rol
        )
        self._auditar(administrador, Operacion.CREACION, usuario.id)
        self._repo.confirmar()
        logger.info(
            "Usuario interno creado usuario_id=%s rol=%s por=%s", usuario.id, rol, administrador.id
        )
        return usuario

    def modificar(
        self, administrador: Usuario, usuario_id: int, cambios: CambiosUsuario
    ) -> Usuario:
        usuario = self._obtener(usuario_id)
        if usuario.rol == NombreRol.CANDIDATO:
            raise OperacionNoPermitida(
                "CANDIDATO_NO_MODIFICABLE",
                "Los datos de un candidato los gestiona el propio candidato; "
                "el administrador solo puede desactivar o reactivar la cuenta.",
            )
        rol = cambios.rol or usuario.rol
        self._exigir_rol_interno(rol)
        if usuario.id == administrador.id and rol != NombreRol.ADMINISTRADOR:
            raise OperacionNoPermitida(
                "AUTOMODIFICACION_NO_PERMITIDA", "No puede quitarse el rol de administrador."
            )

        self._repo.actualizar_datos(
            usuario.id,
            (cambios.nombre or usuario.nombre).strip(),
            normalizar_correo(cambios.correo or usuario.correo),
            rol,
        )
        if cambios.contrasena:
            self._repo.actualizar_contrasena(usuario.id, self._hasher.hashear(cambios.contrasena))
            self._repo.invalidar_tokens(usuario.id, TipoToken.RENOVACION_SESION)
        self._auditar(administrador, Operacion.MODIFICACION, usuario.id)
        self._repo.confirmar()
        logger.info("Usuario modificado usuario_id=%s por=%s", usuario.id, administrador.id)
        return self._obtener(usuario.id)

    def desactivar(self, administrador: Usuario, usuario_id: int) -> Usuario:
        usuario = self._obtener(usuario_id)
        if usuario.id == administrador.id:
            raise OperacionNoPermitida(
                "AUTODESACTIVACION_NO_PERMITIDA", "No puede desactivar su propia cuenta."
            )
        self._repo.cambiar_estado(usuario.id, EstadoUsuario.INACTIVO)
        self._repo.invalidar_tokens(usuario.id, TipoToken.RENOVACION_SESION)
        self._auditar(administrador, Operacion.MODIFICACION, usuario.id)
        self._repo.confirmar()
        logger.info("Usuario desactivado usuario_id=%s por=%s", usuario.id, administrador.id)
        return self._obtener(usuario.id)

    def reactivar(self, administrador: Usuario, usuario_id: int) -> Usuario:
        usuario = self._obtener(usuario_id)
        # Un candidato que nunca verificó su correo vuelve a quedar pendiente.
        estado = (
            EstadoUsuario.ACTIVO
            if usuario.correo_verificado
            else EstadoUsuario.PENDIENTE_VERIFICACION
        )
        self._repo.cambiar_estado(usuario.id, estado)
        self._auditar(administrador, Operacion.MODIFICACION, usuario.id)
        self._repo.confirmar()
        logger.info("Usuario reactivado usuario_id=%s por=%s", usuario.id, administrador.id)
        return self._obtener(usuario.id)

    def eliminar(self, administrador: Usuario, usuario_id: int) -> None:
        usuario = self._obtener(usuario_id)
        if usuario.id == administrador.id:
            raise OperacionNoPermitida(
                "AUTOELIMINACION_NO_PERMITIDA", "No puede eliminar su propia cuenta."
            )
        if self._repo.tiene_vacantes(usuario.id):
            raise OperacionNoPermitida(
                "USUARIO_CON_VACANTES",
                "Este reclutador tiene vacantes; desactive la cuenta en lugar de eliminarla.",
            )
        self._auditar(administrador, Operacion.ELIMINACION, usuario.id)
        self._repo.eliminar(usuario.id)
        self._repo.confirmar()
        logger.info("Usuario eliminado usuario_id=%s por=%s", usuario.id, administrador.id)

    def _obtener(self, usuario_id: int) -> Usuario:
        usuario = self._repo.buscar_por_id(usuario_id)
        if usuario is None:
            raise UsuarioNoEncontrado()
        return usuario

    @staticmethod
    def _exigir_rol_interno(rol: NombreRol) -> None:
        if rol not in ROLES_INTERNOS:
            raise OperacionNoPermitida(
                "ROL_NO_PERMITIDO",
                "Solo se crean cuentas de administrador o reclutador; "
                "los candidatos se registran por su cuenta.",
            )
