"""Endpoints de postulaciones (T15: RF-11, RF-12 y RF-15)."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel

from app.application.job_applications.postulaciones import ServicioPostulaciones
from app.domain.job_applications.entities import EstadoPostulacion
from app.domain.users.entities import NombreRol, Usuario
from app.interfaces.api.dependencies import obtener_servicio_postulaciones
from app.interfaces.api.seguridad import requerir_rol

Servicio = Annotated[ServicioPostulaciones, Depends(obtener_servicio_postulaciones)]
Candidato = Annotated[Usuario, Depends(requerir_rol(NombreRol.CANDIDATO))]
Reclutador = Annotated[Usuario, Depends(requerir_rol(NombreRol.RECLUTADOR))]

router_candidato = APIRouter(prefix="/candidato/postulaciones", tags=["Postulaciones (candidato)"])
router_reclutador = APIRouter(prefix="/reclutador", tags=["Postulaciones (reclutador)"])


class SolicitudPostulacion(BaseModel):
    vacante_id: int


class PostulacionCandidatoSalida(BaseModel):
    """Sin análisis ni nivel de coincidencia (RF-12)."""

    id: int
    vacante_id: int
    cargo: str
    estado: str
    fecha: datetime


class PostulacionCreada(BaseModel):
    id: int
    vacante_id: int
    estado: str
    fecha: datetime


class PostulacionReclutadorSalida(BaseModel):
    id: int
    vacante_id: int
    candidato_id: int
    nombre_candidato: str
    estado: str
    fecha: datetime
    requiere_revision: bool


class SolicitudCambioEstado(BaseModel):
    estado: EstadoPostulacion


# --- Candidato ---


@router_candidato.post("", status_code=status.HTTP_201_CREATED, response_model=PostulacionCreada)
def postularse(
    solicitud: SolicitudPostulacion, candidato: Candidato, servicio: Servicio
) -> PostulacionCreada:
    p = servicio.postularse(candidato.id, solicitud.vacante_id)
    return PostulacionCreada(id=p.id, vacante_id=p.vacante_id, estado=p.estado.value, fecha=p.fecha)


@router_candidato.get("", response_model=list[PostulacionCandidatoSalida])
def mis_postulaciones(candidato: Candidato, servicio: Servicio) -> list[PostulacionCandidatoSalida]:
    return [
        PostulacionCandidatoSalida(
            id=p.id, vacante_id=p.vacante_id, cargo=p.cargo, estado=p.estado.value, fecha=p.fecha
        )
        for p in servicio.listar_del_candidato(candidato.id)
    ]


@router_candidato.get("/{postulacion_id}", response_model=PostulacionCandidatoSalida)
def ver_mi_postulacion(
    postulacion_id: int, candidato: Candidato, servicio: Servicio
) -> PostulacionCandidatoSalida:
    p = servicio.obtener_del_candidato(candidato.id, postulacion_id)
    return PostulacionCandidatoSalida(
        id=p.id, vacante_id=p.vacante_id, cargo=p.cargo, estado=p.estado.value, fecha=p.fecha
    )


# --- Reclutador ---


@router_reclutador.get(
    "/vacantes/{vacante_id}/postulaciones", response_model=list[PostulacionReclutadorSalida]
)
def postulaciones_de_vacante(
    vacante_id: int,
    reclutador: Reclutador,
    servicio: Servicio,
    estado: EstadoPostulacion | None = None,
) -> list[PostulacionReclutadorSalida]:
    return [
        PostulacionReclutadorSalida(
            id=p.id,
            vacante_id=p.vacante_id,
            candidato_id=p.candidato_id,
            nombre_candidato=p.nombre_candidato,
            estado=p.estado.value,
            fecha=p.fecha,
            requiere_revision=p.requiere_revision,
        )
        for p in servicio.listar_de_vacante(reclutador.id, vacante_id, estado)
    ]


@router_reclutador.put("/postulaciones/{postulacion_id}/estado", response_model=PostulacionCreada)
def cambiar_estado(
    postulacion_id: int,
    solicitud: SolicitudCambioEstado,
    reclutador: Reclutador,
    servicio: Servicio,
) -> PostulacionCreada:
    p = servicio.cambiar_estado(reclutador.id, postulacion_id, solicitud.estado)
    return PostulacionCreada(id=p.id, vacante_id=p.vacante_id, estado=p.estado.value, fecha=p.fecha)
