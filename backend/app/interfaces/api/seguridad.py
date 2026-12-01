"""Dependencias de seguridad por rol y por propietario del recurso (T07, RN-01).

Uso en los routers:

    @router.get("/vacantes", dependencies=[Depends(requerir_rol(NombreRol.RECLUTADOR))])
    def listar(...): ...

    def ver_perfil(candidato_usuario_id: int, usuario: UsuarioActual):
        exigir_propietario(usuario, candidato_usuario_id)

El token de acceso llega en la cabecera `Authorization: Bearer <token>`. Next.js lo
toma de la cookie httpOnly y lo reenvía (PLAN.md sección 4).
"""

from collections.abc import Callable
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.domain.errors import AccesoDenegado, NoAutenticado
from app.domain.users.entities import NombreRol, Usuario
from app.infrastructure.database.repositorio_usuarios import RepositorioUsuariosSQL
from app.infrastructure.security.jwt_acceso import EmisorJWT
from app.interfaces.api.dependencies import obtener_emisor_jwt, obtener_repositorio_usuarios

_bearer = HTTPBearer(auto_error=False, description="Token de acceso JWT")


def obtener_usuario_actual(
    credenciales: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    emisor: Annotated[EmisorJWT, Depends(obtener_emisor_jwt)],
    repositorio: Annotated[RepositorioUsuariosSQL, Depends(obtener_repositorio_usuarios)],
) -> Usuario:
    if credenciales is None:
        raise NoAutenticado()
    datos = emisor.validar(credenciales.credentials)
    # Se consulta la cuenta en cada petición: una cuenta desactivada pierde el acceso
    # sin esperar a que venza el token.
    usuario = repositorio.buscar_por_id(datos.usuario_id)
    if usuario is None or not usuario.puede_ingresar():
        raise NoAutenticado()
    return usuario


UsuarioActual = Annotated[Usuario, Depends(obtener_usuario_actual)]


def requerir_rol(*roles: NombreRol) -> Callable[[Usuario], Usuario]:
    """Dependencia que solo deja pasar a los roles indicados."""

    def _verificar(usuario: UsuarioActual) -> Usuario:
        if usuario.rol not in roles:
            raise AccesoDenegado()
        return usuario

    return _verificar


def exigir_propietario(usuario: Usuario, propietario_usuario_id: int) -> None:
    """Un candidato solo accede a sus propios datos (RN-01, CP-10)."""
    if usuario.id != propietario_usuario_id:
        raise AccesoDenegado()
