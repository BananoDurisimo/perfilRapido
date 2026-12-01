"""Endpoints de postulaciones (T15: RF-11, RF-12 y RF-15; T17: análisis en segundo plano)."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, status
from pydantic import BaseModel

from app.application.analysis.analizar import ServicioAnalisis
from app.application.job_applications.postulaciones import ServicioPostulaciones
from app.domain.analysis.entities import Analisis
from app.domain.analysis.ports import ProveedorIA
from app.domain.job_applications.entities import EstadoPostulacion
from app.domain.users.entities import NombreRol, Usuario
from app.interfaces.api.dependencies import (
    obtener_proveedor_ia,
    obtener_servicio_analisis,
    obtener_servicio_postulaciones,
)
from app.interfaces.api.seguridad import requerir_rol
from app.interfaces.api.tareas import ejecutar_analisis

Servicio = Annotated[ServicioPostulaciones, Depends(obtener_servicio_postulaciones)]
ServicioDeAnalisis = Annotated[ServicioAnalisis, Depends(obtener_servicio_analisis)]
Proveedor = Annotated[ProveedorIA, Depends(obtener_proveedor_ia)]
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
    estado_analisis: str | None
    nivel_coincidencia: str | None


class AnalisisSalida(BaseModel):
    estado: str
    fecha_actualizacion: datetime
    resumen: str | None = None
    habilidades_detectadas: list[str] = []
    nivel_coincidencia: str | None = None
    explicacion: str | None = None
    reintentable: bool

    @classmethod
    def desde(cls, analisis: Analisis) -> "AnalisisSalida":
        r = analisis.resultado
        return cls(
            estado=analisis.estado.value,
            fecha_actualizacion=analisis.fecha_actualizacion,
            resumen=r.resumen if r else None,
            habilidades_detectadas=r.habilidades_detectadas if r else [],
            nivel_coincidencia=r.nivel_coincidencia.value if r else None,
            explicacion=r.explicacion if r else None,
            reintentable=analisis.reintentable,
        )


class DetallePostulacionSalida(BaseModel):
    id: int
    vacante_id: int
    cargo: str
    estado: str
    fecha: datetime
    candidato_id: int
    nombre_candidato: str
    correo_candidato: str
    telefono: str | None
    formacion: str | None
    experiencia: str | None
    certificaciones: str | None
    habilidades: list[str]
    requiere_revision: bool
    analisis: AnalisisSalida | None


class SolicitudCambioEstado(BaseModel):
    estado: EstadoPostulacion


# --- Candidato ---


@router_candidato.post("", status_code=status.HTTP_201_CREATED, response_model=PostulacionCreada)
def postularse(
    solicitud: SolicitudPostulacion,
    candidato: Candidato,
    servicio: Servicio,
    analisis: ServicioDeAnalisis,
    proveedor: Proveedor,
    tareas: BackgroundTasks,
) -> PostulacionCreada:
    p = servicio.postularse(candidato.id, solicitud.vacante_id)
    # El análisis queda pendiente y se ejecuta después de responder (RNF-01, CP-16).
    analisis.preparar(p.id)
    tareas.add_task(ejecutar_analisis, p.id, proveedor)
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
            estado_analisis=p.estado_analisis.value if p.estado_analisis else None,
            nivel_coincidencia=p.nivel_coincidencia.value if p.nivel_coincidencia else None,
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


@router_reclutador.get("/postulaciones/{postulacion_id}", response_model=DetallePostulacionSalida)
def detalle_postulacion(
    postulacion_id: int, reclutador: Reclutador, servicio: Servicio
) -> DetallePostulacionSalida:
    d = servicio.detalle_para_reclutador(reclutador.id, postulacion_id)
    return DetallePostulacionSalida(
        id=d.postulacion.id,
        vacante_id=d.postulacion.vacante_id,
        cargo=d.cargo,
        estado=d.postulacion.estado.value,
        fecha=d.postulacion.fecha,
        candidato_id=d.postulacion.candidato_id,
        nombre_candidato=d.nombre_candidato,
        correo_candidato=d.correo_candidato,
        telefono=d.telefono,
        formacion=d.formacion,
        experiencia=d.experiencia,
        certificaciones=d.certificaciones,
        habilidades=d.habilidades,
        requiere_revision=d.requiere_revision,
        analisis=AnalisisSalida.desde(d.analisis) if d.analisis else None,
    )


@router_reclutador.post(
    "/postulaciones/{postulacion_id}/analisis/reintentar",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=AnalisisSalida,
)
def reintentar_analisis(
    postulacion_id: int,
    reclutador: Reclutador,
    servicio: Servicio,
    analisis: ServicioDeAnalisis,
    proveedor: Proveedor,
    tareas: BackgroundTasks,
) -> AnalisisSalida:
    servicio.obtener_para_reclutador(reclutador.id, postulacion_id)
    pendiente = analisis.marcar_para_reintento(postulacion_id)
    tareas.add_task(ejecutar_analisis, postulacion_id, proveedor)
    return AnalisisSalida.desde(pendiente)


class ResumenSalida(BaseModel):
    vacantes_por_estado: dict[str, int]
    postulaciones_por_estado: dict[str, int]
    analisis_por_nivel: dict[str, int]
    analisis_pendientes: int
    analisis_con_error: int
    perfiles_en_revision: int


@router_reclutador.get("/resumen", response_model=ResumenSalida)
def resumen_reclutador(reclutador: Reclutador, servicio: Servicio) -> ResumenSalida:
    r = servicio.resumen(reclutador.id)
    return ResumenSalida(
        vacantes_por_estado=r.vacantes_por_estado,
        postulaciones_por_estado=r.postulaciones_por_estado,
        analisis_por_nivel=r.analisis_por_nivel,
        analisis_pendientes=r.analisis_pendientes,
        analisis_con_error=r.analisis_con_error,
        perfiles_en_revision=r.perfiles_en_revision,
    )
