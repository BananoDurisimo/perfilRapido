"""Administración de usuarios (T09: RF-05). Solo para el rol administrador."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.application.users.administracion import (
    CambiosUsuario,
    ServicioAdministracionUsuarios,
)
from app.domain.users.entities import EstadoUsuario, NombreRol, Usuario
from app.interfaces.api.dependencies import obtener_servicio_administracion
from app.interfaces.api.schemas.usuarios import (
    SolicitudCrearUsuario,
    SolicitudModificarUsuario,
    UsuarioAdministrado,
)
from app.interfaces.api.seguridad import requerir_rol

router = APIRouter(prefix="/admin/usuarios", tags=["Administración de usuarios"])

Servicio = Annotated[ServicioAdministracionUsuarios, Depends(obtener_servicio_administracion)]
Administrador = Annotated[Usuario, Depends(requerir_rol(NombreRol.ADMINISTRADOR))]


def _salida(usuario: Usuario) -> UsuarioAdministrado:
    return UsuarioAdministrado(
        id=usuario.id,
        nombre=usuario.nombre,
        correo=usuario.correo,
        rol=usuario.rol.value,
        estado=usuario.estado.value,
        correo_verificado=usuario.correo_verificado,
    )


@router.get("", response_model=list[UsuarioAdministrado])
def listar_usuarios(
    _: Administrador,
    servicio: Servicio,
    rol: NombreRol | None = None,
    estado: EstadoUsuario | None = None,
) -> list[UsuarioAdministrado]:
    return [_salida(u) for u in servicio.listar(rol, estado)]


@router.post("", status_code=status.HTTP_201_CREATED, response_model=UsuarioAdministrado)
def crear_usuario(
    solicitud: SolicitudCrearUsuario, administrador: Administrador, servicio: Servicio
) -> UsuarioAdministrado:
    usuario = servicio.crear_interno(
        administrador,
        solicitud.nombre,
        solicitud.correo,
        solicitud.contrasena,
        NombreRol(solicitud.rol),
    )
    return _salida(usuario)


@router.patch("/{usuario_id}", response_model=UsuarioAdministrado)
def modificar_usuario(
    usuario_id: int,
    solicitud: SolicitudModificarUsuario,
    administrador: Administrador,
    servicio: Servicio,
) -> UsuarioAdministrado:
    cambios = CambiosUsuario(
        nombre=solicitud.nombre,
        correo=solicitud.correo,
        rol=NombreRol(solicitud.rol) if solicitud.rol else None,
        contrasena=solicitud.contrasena,
    )
    return _salida(servicio.modificar(administrador, usuario_id, cambios))


@router.post("/{usuario_id}/desactivar", response_model=UsuarioAdministrado)
def desactivar_usuario(
    usuario_id: int, administrador: Administrador, servicio: Servicio
) -> UsuarioAdministrado:
    return _salida(servicio.desactivar(administrador, usuario_id))


@router.delete("/{usuario_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_usuario(usuario_id: int, administrador: Administrador, servicio: Servicio) -> None:
    servicio.eliminar(administrador, usuario_id)


@router.post("/{usuario_id}/reactivar", response_model=UsuarioAdministrado)
def reactivar_usuario(
    usuario_id: int, administrador: Administrador, servicio: Servicio
) -> UsuarioAdministrado:
    return _salida(servicio.reactivar(administrador, usuario_id))
