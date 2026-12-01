"""Endpoints del candidato sobre su hoja de vida y su perfil (T11 y T12).

La hoja de vida se envía como cuerpo binario de la petición (no multipart), con el
nombre original en la cabecera `X-Nombre-Archivo` (codificado como URL si tiene
tildes). Así no se necesita una dependencia adicional; el route handler de Next.js
reenvía el archivo de esta forma.
"""

from datetime import datetime
from typing import Annotated
from urllib.parse import unquote

from fastapi import APIRouter, Depends, Header, Request, status
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from app.application.candidates.cuenta import ServicioCuentaCandidato
from app.application.candidates.perfil import ServicioPerfil
from app.domain.candidates.entities import TAMANO_MAXIMO_BYTES, DatosPerfil, Perfil
from app.domain.candidates.errors import ArchivoDemasiadoGrande
from app.domain.users.entities import NombreRol, Usuario
from app.interfaces.api.dependencies import (
    obtener_servicio_cuenta_candidato,
    obtener_servicio_perfil,
)
from app.interfaces.api.seguridad import requerir_rol

router = APIRouter(prefix="/candidato", tags=["Candidato"])

Candidato = Annotated[Usuario, Depends(requerir_rol(NombreRol.CANDIDATO))]
ServicioDePerfil = Annotated[ServicioPerfil, Depends(obtener_servicio_perfil)]
ServicioDeCuenta = Annotated[ServicioCuentaCandidato, Depends(obtener_servicio_cuenta_candidato)]


class PerfilSalida(BaseModel):
    telefono: str | None
    formacion: str | None
    experiencia: str | None
    certificaciones: str | None
    habilidades: list[str]
    requiere_revision: bool
    tiene_hoja_de_vida: bool
    fecha_carga_hoja_de_vida: datetime | None

    @classmethod
    def desde(cls, perfil: Perfil) -> "PerfilSalida":
        return cls(
            telefono=perfil.datos.telefono,
            formacion=perfil.datos.formacion,
            experiencia=perfil.datos.experiencia,
            certificaciones=perfil.datos.certificaciones,
            habilidades=perfil.datos.habilidades,
            requiere_revision=perfil.requiere_revision,
            tiene_hoja_de_vida=perfil.tiene_hoja_de_vida,
            fecha_carga_hoja_de_vida=perfil.fecha_carga_hoja_de_vida,
        )


class SolicitudCorreccionPerfil(BaseModel):
    telefono: str | None = Field(default=None, max_length=30)
    formacion: str | None = Field(default=None, max_length=10000)
    experiencia: str | None = Field(default=None, max_length=20000)
    certificaciones: str | None = Field(default=None, max_length=5000)
    habilidades: list[str] = Field(default_factory=list, max_length=100)


class SolicitudEliminarCuenta(BaseModel):
    contrasena: str = Field(min_length=1, max_length=128)


async def leer_cuerpo_limitado(request: Request) -> bytes:
    """Lee el cuerpo sin pasar de 5 MB: un archivo enorme se corta sin cargarlo entero."""
    declarado = request.headers.get("content-length")
    if declarado and declarado.isdigit() and int(declarado) > TAMANO_MAXIMO_BYTES:
        raise ArchivoDemasiadoGrande()
    partes: list[bytes] = []
    total = 0
    async for parte in request.stream():
        total += len(parte)
        if total > TAMANO_MAXIMO_BYTES:
            raise ArchivoDemasiadoGrande()
        partes.append(parte)
    return b"".join(partes)


@router.put("/hoja-de-vida", response_model=PerfilSalida)
async def cargar_hoja_de_vida(
    request: Request,
    candidato: Candidato,
    servicio: ServicioDePerfil,
    x_nombre_archivo: Annotated[str, Header(max_length=255)],
) -> PerfilSalida:
    contenido = await leer_cuerpo_limitado(request)
    # Leer un PDF o DOCX es trabajo de CPU: se hace fuera del bucle de eventos.
    perfil = await run_in_threadpool(
        servicio.procesar_hoja_de_vida, candidato.id, unquote(x_nombre_archivo), contenido
    )
    return PerfilSalida.desde(perfil)


@router.get("/perfil", response_model=PerfilSalida)
def ver_perfil(candidato: Candidato, servicio: ServicioDePerfil) -> PerfilSalida:
    return PerfilSalida.desde(servicio.consultar(candidato.id))


@router.put("/perfil", response_model=PerfilSalida)
def corregir_perfil(
    solicitud: SolicitudCorreccionPerfil, candidato: Candidato, servicio: ServicioDePerfil
) -> PerfilSalida:
    cambios = DatosPerfil(
        telefono=solicitud.telefono,
        formacion=solicitud.formacion,
        experiencia=solicitud.experiencia,
        certificaciones=solicitud.certificaciones,
        habilidades=solicitud.habilidades,
    )
    return PerfilSalida.desde(servicio.corregir(candidato.id, cambios))


@router.post("/cuenta/eliminar", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_cuenta(
    solicitud: SolicitudEliminarCuenta, candidato: Candidato, servicio: ServicioDeCuenta
) -> None:
    servicio.eliminar_cuenta(candidato.id, solicitud.contrasena)
