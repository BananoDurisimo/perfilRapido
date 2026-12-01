"""Endpoints de registro y verificación de candidatos (T06: RF-01 y RF-02)."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.application.users.registro import DatosRegistro, ServicioRegistro
from app.interfaces.api.dependencies import obtener_servicio_registro
from app.interfaces.api.schemas.auth import (
    RespuestaMensaje,
    RespuestaRegistro,
    SolicitudReenvio,
    SolicitudRegistro,
    SolicitudVerificacion,
)

router = APIRouter(prefix="/auth", tags=["Autenticación"])

Servicio = Annotated[ServicioRegistro, Depends(obtener_servicio_registro)]


@router.post("/registro", status_code=status.HTTP_201_CREATED, response_model=RespuestaRegistro)
def registrar(solicitud: SolicitudRegistro, servicio: Servicio) -> RespuestaRegistro:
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
def verificar_correo(solicitud: SolicitudVerificacion, servicio: Servicio) -> RespuestaMensaje:
    servicio.verificar(solicitud.token)
    return RespuestaMensaje(mensaje="Correo verificado. Ya puedes iniciar sesión.")


@router.post(
    "/reenviar-verificacion",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=RespuestaMensaje,
)
def reenviar_verificacion(solicitud: SolicitudReenvio, servicio: Servicio) -> RespuestaMensaje:
    servicio.reenviar(solicitud.correo)
    # Misma respuesta exista o no la cuenta.
    return RespuestaMensaje(
        mensaje="Si la cuenta existe y está pendiente, enviamos un nuevo enlace."
    )
