"""Endpoints de autenticación.

- T06 (RF-01, RF-02): registro, verificación de correo y reenvío del enlace.
- T07 (RF-03): inicio de sesión, renovación, cierre de sesión y usuario actual.
- T08 (RF-04): recuperación de contraseña.
"""

import secrets
from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from app.application.users.recuperacion import ServicioRecuperacion
from app.application.users.registro import DatosRegistro, ServicioRegistro
from app.application.users.sesion import ServicioSesion
from app.domain.users.entities import ParTokens, Usuario, normalizar_correo
from app.domain.users.errors import CredencialesInvalidas, EnlaceInvalido
from app.interfaces.api.dependencies import (
    Limitadores,
    obtener_configuracion,
    obtener_limitadores,
    obtener_servicio_recuperacion,
    obtener_servicio_registro,
    obtener_servicio_sesion,
)
from app.interfaces.api.schemas.auth import (
    RespuestaMensaje,
    RespuestaRegistro,
    RespuestaSesion,
    RespuestaUsuario,
    SolicitudLogin,
    SolicitudRecuperacion,
    SolicitudReenvio,
    SolicitudRegistro,
    SolicitudRenovacion,
    SolicitudRestablecimiento,
    SolicitudVerificacion,
)
from app.interfaces.api.seguridad import UsuarioActual

router = APIRouter(prefix="/auth", tags=["Autenticación"])

Registro = Annotated[ServicioRegistro, Depends(obtener_servicio_registro)]
Sesion = Annotated[ServicioSesion, Depends(obtener_servicio_sesion)]
Limites = Annotated[Limitadores, Depends(obtener_limitadores)]
Recuperacion = Annotated[ServicioRecuperacion, Depends(obtener_servicio_recuperacion)]


def ip_del_cliente(request: Request, clave_proxy: str) -> str:
    """IP del navegador para los límites de intentos.

    El navegador habla con Next.js, no con la API: sin esto todas las peticiones
    llegarían con la IP del servidor de Next.js y compartirían un solo límite. Next.js
    envía la IP real con la clave compartida CLAVE_PROXY; sin la clave (o si no coincide)
    se usa la IP de la conexión, que el cliente no puede falsificar.
    """
    ip = request.headers.get("x-cliente-ip", "").strip()
    enviada = request.headers.get("x-clave-proxy", "")
    if clave_proxy and ip and secrets.compare_digest(enviada.encode(), clave_proxy.encode()):
        return ip[:64]
    return request.client.host if request.client else "desconocida"


def _ip(request: Request) -> str:
    return ip_del_cliente(request, obtener_configuracion().clave_proxy)


def _respuesta_sesion(usuario: Usuario, par: ParTokens) -> RespuestaSesion:
    return RespuestaSesion(
        token_acceso=par.acceso,
        token_renovacion=par.renovacion,
        expira_en=par.acceso_expira_en,
        rol=usuario.rol.value,
        nombre=usuario.nombre,
    )


# --- Registro y verificación (T06) ---


@router.post("/registro", status_code=status.HTTP_201_CREATED, response_model=RespuestaRegistro)
def registrar(
    solicitud: SolicitudRegistro, servicio: Registro, limites: Limites, request: Request
) -> RespuestaRegistro:
    clave = f"registro:{_ip(request)}"
    limites.registro_ip.verificar(clave)
    limites.registro_ip.registrar(clave)
    resultado = servicio.registrar(
        DatosRegistro(
            nombre=solicitud.nombre,
            correo=solicitud.correo,
            contrasena=solicitud.contrasena,
            acepta_politica=solicitud.acepta_politica,
        )
    )
    if resultado.correo_enviado:
        mensaje = "Cuenta creada. Revisa tu correo para verificarla."
    else:
        mensaje = "Cuenta creada, pero no se pudo enviar el correo. Solicita el reenvío."
    return RespuestaRegistro(mensaje=mensaje, correo_enviado=resultado.correo_enviado)


@router.post("/verificar-correo", response_model=RespuestaMensaje)
def verificar_correo(solicitud: SolicitudVerificacion, servicio: Registro) -> RespuestaMensaje:
    servicio.verificar(solicitud.token)
    return RespuestaMensaje(mensaje="Correo verificado. Ya puedes iniciar sesión.")


@router.post(
    "/reenviar-verificacion",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=RespuestaMensaje,
)
def reenviar_verificacion(
    solicitud: SolicitudReenvio, servicio: Registro, limites: Limites, request: Request
) -> RespuestaMensaje:
    clave = f"reenvio:{_ip(request)}"
    limites.registro_ip.verificar(clave)
    limites.registro_ip.registrar(clave)
    servicio.reenviar(solicitud.correo)
    # Misma respuesta exista o no la cuenta.
    return RespuestaMensaje(
        mensaje="Si la cuenta existe y está pendiente, enviamos un nuevo enlace."
    )


# --- Sesión (T07) ---


@router.post("/login", response_model=RespuestaSesion)
def iniciar_sesion(
    solicitud: SolicitudLogin, servicio: Sesion, limites: Limites, request: Request
) -> RespuestaSesion:
    clave_correo = f"login:{normalizar_correo(solicitud.correo)}"
    clave_ip = f"login-ip:{_ip(request)}"
    limites.login_correo.verificar(clave_correo)
    limites.login_ip.verificar(clave_ip)
    try:
        usuario, par = servicio.iniciar_sesion(solicitud.correo, solicitud.contrasena)
    except CredencialesInvalidas:
        # Solo cuentan los fallos de credenciales.
        limites.login_correo.registrar(clave_correo)
        limites.login_ip.registrar(clave_ip)
        raise
    limites.login_correo.reiniciar(clave_correo)
    return _respuesta_sesion(usuario, par)


@router.post("/renovar", response_model=RespuestaSesion)
def renovar_sesion(solicitud: SolicitudRenovacion, servicio: Sesion) -> RespuestaSesion:
    usuario, par = servicio.renovar(solicitud.token_renovacion)
    return _respuesta_sesion(usuario, par)


@router.post("/cerrar-sesion", status_code=status.HTTP_204_NO_CONTENT)
def cerrar_sesion(solicitud: SolicitudRenovacion, servicio: Sesion) -> None:
    servicio.cerrar_sesion(solicitud.token_renovacion)


@router.get("/yo", response_model=RespuestaUsuario)
def usuario_actual(usuario: UsuarioActual) -> RespuestaUsuario:
    return RespuestaUsuario(
        id=usuario.id, nombre=usuario.nombre, correo=usuario.correo, rol=usuario.rol.value
    )


# --- Recuperación de contraseña (T08) ---


@router.post(
    "/recuperar-contrasena",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=RespuestaMensaje,
)
def solicitar_recuperacion(
    solicitud: SolicitudRecuperacion, servicio: Recuperacion, limites: Limites, request: Request
) -> RespuestaMensaje:
    clave = f"recuperar:{_ip(request)}"
    limites.registro_ip.verificar(clave)
    limites.registro_ip.registrar(clave)
    servicio.solicitar(solicitud.correo)
    # Misma respuesta exista o no el correo (RF-04).
    return RespuestaMensaje(
        mensaje="Si el correo está registrado, enviamos un enlace para restablecer la contraseña."
    )


@router.post("/restablecer-contrasena", response_model=RespuestaMensaje)
def restablecer_contrasena(
    solicitud: SolicitudRestablecimiento,
    servicio: Recuperacion,
    limites: Limites,
    request: Request,
) -> RespuestaMensaje:
    clave = f"restablecer:{_ip(request)}"
    limites.restablecer_ip.verificar(clave)
    try:
        servicio.restablecer(solicitud.token, solicitud.nueva_contrasena)
    except EnlaceInvalido:
        limites.restablecer_ip.registrar(clave)
        raise
    return RespuestaMensaje(mensaje="Contraseña actualizada. Ya puedes iniciar sesión.")
