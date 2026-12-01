"""Endpoints del candidato sobre su hoja de vida y su perfil (T11 y T12).

La hoja de vida se envía como cuerpo binario de la petición (no multipart), con el
nombre original en la cabecera `X-Nombre-Archivo` (codificado como URL si tiene
tildes). Así no se necesita una dependencia adicional; el route handler de Next.js
reenvía el archivo de esta forma.
"""

from datetime import datetime
from typing import Annotated
from urllib.parse import unquote

from fastapi import APIRouter, Depends, Header, Request
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool

from app.application.candidates.perfil import ServicioPerfil
from app.domain.candidates.entities import TAMANO_MAXIMO_BYTES, Perfil
from app.domain.candidates.errors import ArchivoDemasiadoGrande
from app.domain.users.entities import NombreRol, Usuario
from app.interfaces.api.dependencies import obtener_servicio_perfil
from app.interfaces.api.seguridad import requerir_rol

router = APIRouter(prefix="/candidato", tags=["Candidato"])

Candidato = Annotated[Usuario, Depends(requerir_rol(NombreRol.CANDIDATO))]
ServicioDePerfil = Annotated[ServicioPerfil, Depends(obtener_servicio_perfil)]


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
    return PerfilSalida.desde(servicio.obtener(candidato.id))
