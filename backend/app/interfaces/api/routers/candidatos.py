"""Endpoints del candidato sobre su hoja de vida y su perfil (T11 en adelante).

La hoja de vida se envía como cuerpo binario de la petición (no multipart), con el
nombre original en la cabecera `X-Nombre-Archivo` (codificado como URL si tiene
tildes). Así no se necesita una dependencia adicional; el route handler de Next.js
reenvía el archivo de esta forma.
"""

from typing import Annotated
from urllib.parse import unquote

from fastapi import APIRouter, Depends, Header, Request
from pydantic import BaseModel

from app.application.candidates.hoja_de_vida import ValidadorHojaDeVida
from app.domain.candidates.entities import TAMANO_MAXIMO_BYTES
from app.domain.candidates.errors import ArchivoDemasiadoGrande
from app.domain.users.entities import NombreRol, Usuario
from app.interfaces.api.dependencies import obtener_validador_hoja_de_vida
from app.interfaces.api.seguridad import requerir_rol

router = APIRouter(prefix="/candidato", tags=["Candidato"])

Candidato = Annotated[Usuario, Depends(requerir_rol(NombreRol.CANDIDATO))]
Validador = Annotated[ValidadorHojaDeVida, Depends(obtener_validador_hoja_de_vida)]


class RespuestaCarga(BaseModel):
    mensaje: str
    tipo: str
    tamano_bytes: int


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


@router.put("/hoja-de-vida", response_model=RespuestaCarga)
async def cargar_hoja_de_vida(
    request: Request,
    _: Candidato,
    validador: Validador,
    x_nombre_archivo: Annotated[str, Header(max_length=255)],
) -> RespuestaCarga:
    contenido = await leer_cuerpo_limitado(request)
    archivo = validador.validar(unquote(x_nombre_archivo), contenido)
    return RespuestaCarga(
        mensaje="Hoja de vida recibida.",
        tipo=archivo.tipo.value,
        tamano_bytes=len(archivo.contenido),
    )
