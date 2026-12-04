"""Endpoints de postulaciones (T15: RF-11, RF-12 y RF-15; T17: análisis en segundo plano)."""

from datetime import date, datetime, time
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Query, status
from pydantic import BaseModel, ConfigDict, Field

from app.application.analysis.analizar import ServicioAnalisis
from app.application.job_applications.postulaciones import ServicioPostulaciones
from app.domain.analysis.entities import Analisis
from app.domain.analysis.ports import ProveedorIA
from app.domain.job_applications.entities import (
    MAXIMO_POR_PAGINA,
    Encuentro,
    EstadoPostulacion,
    PostulacionDelCandidato,
    PostulacionParaReclutador,
)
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
Limite = Annotated[int, Query(ge=1, le=MAXIMO_POR_PAGINA)]
Desplazamiento = Annotated[int, Query(ge=0)]

router_candidato = APIRouter(prefix="/candidato/postulaciones", tags=["Postulaciones (candidato)"])
router_reclutador = APIRouter(prefix="/reclutador", tags=["Postulaciones (reclutador)"])


class SolicitudPostulacion(BaseModel):
    vacante_id: int


class CitacionSalida(BaseModel):
    """La misma citación que recibió por correo el candidato seleccionado."""

    direccion: str
    fecha: date
    hora: time
    telefono: str


class PostulacionCandidatoSalida(BaseModel):
    """Sin análisis ni nivel de coincidencia (RF-12)."""

    id: int
    vacante_id: int
    cargo: str
    cargo_traducido: dict[str, str] | None
    estado: str
    fecha: datetime
    # El reclutador cambió el estado y el candidato todavía no lo ha visto.
    novedad: bool
    fecha_cambio_estado: datetime | None
    # Solo si fue seleccionada.
    citacion: CitacionSalida | None = None

    @classmethod
    def desde(cls, p: PostulacionDelCandidato) -> "PostulacionCandidatoSalida":
        return cls(
            id=p.id,
            vacante_id=p.vacante_id,
            cargo=p.cargo,
            cargo_traducido=p.cargo_traducido,
            estado=p.estado.value,
            fecha=p.fecha,
            novedad=p.novedad,
            fecha_cambio_estado=p.fecha_cambio_estado,
            citacion=(
                CitacionSalida(
                    direccion=p.citacion.direccion,
                    fecha=p.citacion.fecha,
                    hora=p.citacion.hora,
                    telefono=p.citacion.telefono,
                )
                if p.citacion
                else None
            ),
        )


class NovedadesSalida(BaseModel):
    cantidad: int


class SolicitudNovedadesVistas(BaseModel):
    ids: list[int] = Field(max_length=500)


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
    cargo: str
    cargo_traducido: dict[str, str] | None
    habilidades_detectadas: list[str]
    habilidades_detectadas_en: list[str]

    @classmethod
    def desde(cls, p: PostulacionParaReclutador) -> "PostulacionReclutadorSalida":
        return cls(
            id=p.id,
            vacante_id=p.vacante_id,
            candidato_id=p.candidato_id,
            nombre_candidato=p.nombre_candidato,
            estado=p.estado.value,
            fecha=p.fecha,
            requiere_revision=p.requiere_revision,
            estado_analisis=p.estado_analisis.value if p.estado_analisis else None,
            nivel_coincidencia=p.nivel_coincidencia.value if p.nivel_coincidencia else None,
            cargo=p.cargo,
            cargo_traducido=p.cargo_traducido,
            habilidades_detectadas=p.habilidades_detectadas,
            habilidades_detectadas_en=p.habilidades_detectadas_en,
        )


class TraduccionAnalisisSalida(BaseModel):
    resumen: str
    habilidades_detectadas: list[str]
    explicacion: str


class AnalisisSalida(BaseModel):
    estado: str
    fecha_actualizacion: datetime
    resumen: str | None = None
    habilidades_detectadas: list[str] = []
    nivel_coincidencia: str | None = None
    explicacion: str | None = None
    # Versión en inglés. Los análisis anteriores no la tienen hasta que se pide.
    traduccion_en: TraduccionAnalisisSalida | None = None
    reintentable: bool

    @classmethod
    def desde(cls, analisis: Analisis) -> "AnalisisSalida":
        r = analisis.resultado
        en = r.traduccion_en if r else None
        return cls(
            estado=analisis.estado.value,
            fecha_actualizacion=analisis.fecha_actualizacion,
            resumen=r.resumen if r else None,
            habilidades_detectadas=r.habilidades_detectadas if r else [],
            nivel_coincidencia=r.nivel_coincidencia.value if r else None,
            explicacion=r.explicacion if r else None,
            traduccion_en=(
                TraduccionAnalisisSalida(
                    resumen=en.resumen,
                    habilidades_detectadas=en.habilidades_detectadas,
                    explicacion=en.explicacion,
                )
                if en
                else None
            ),
            reintentable=analisis.reintentable,
        )


class DetallePostulacionSalida(BaseModel):
    id: int
    vacante_id: int
    cargo: str
    cargo_traducido: dict[str, str] | None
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


class SolicitudEncuentro(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    # En una sola línea: el texto va en el correo que recibe el candidato.
    direccion: str = Field(min_length=5, max_length=200, pattern=r"^[^\r\n<>]+$")
    fecha: date
    hora: time
    telefono: str = Field(pattern=r"^\+?[0-9][0-9 ()-]{6,19}$")

    def a_entidad(self) -> Encuentro:
        return Encuentro(self.direccion, self.fecha, self.hora.replace(tzinfo=None), self.telefono)


class SolicitudCambioEstado(BaseModel):
    estado: EstadoPostulacion
    # Obligatorio al pasar a "seleccionada"; en los demás estados se ignora.
    encuentro: SolicitudEncuentro | None = None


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
        PostulacionCandidatoSalida.desde(p) for p in servicio.listar_del_candidato(candidato.id)
    ]


# Antes de "/{postulacion_id}": si no, "novedades" se leería como un id.
@router_candidato.get("/novedades", response_model=NovedadesSalida)
def contar_novedades(candidato: Candidato, servicio: Servicio) -> NovedadesSalida:
    return NovedadesSalida(cantidad=servicio.contar_novedades(candidato.id))


@router_candidato.post("/novedades/vistas", status_code=status.HTTP_204_NO_CONTENT)
def marcar_novedades_vistas(
    solicitud: SolicitudNovedadesVistas, candidato: Candidato, servicio: Servicio
) -> None:
    servicio.marcar_novedades_vistas(candidato.id, solicitud.ids)


@router_candidato.get("/{postulacion_id}", response_model=PostulacionCandidatoSalida)
def ver_mi_postulacion(
    postulacion_id: int, candidato: Candidato, servicio: Servicio
) -> PostulacionCandidatoSalida:
    return PostulacionCandidatoSalida.desde(
        servicio.obtener_del_candidato(candidato.id, postulacion_id)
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
    limite: Limite = MAXIMO_POR_PAGINA,
    desplazamiento: Desplazamiento = 0,
) -> list[PostulacionReclutadorSalida]:
    return [
        PostulacionReclutadorSalida.desde(p)
        for p in servicio.listar_de_vacante(
            reclutador.id, vacante_id, estado, limite, desplazamiento
        )
    ]


@router_reclutador.get("/postulaciones", response_model=list[PostulacionReclutadorSalida])
def postulaciones_del_reclutador(
    reclutador: Reclutador,
    servicio: Servicio,
    limite: Limite = MAXIMO_POR_PAGINA,
    desplazamiento: Desplazamiento = 0,
) -> list[PostulacionReclutadorSalida]:
    """Las de todas sus vacantes (dashboard y página de postulaciones), por páginas."""
    return [
        PostulacionReclutadorSalida.desde(p)
        for p in servicio.listar_de_reclutador(reclutador.id, limite, desplazamiento)
    ]


@router_reclutador.put("/postulaciones/{postulacion_id}/estado", response_model=PostulacionCreada)
def cambiar_estado(
    postulacion_id: int,
    solicitud: SolicitudCambioEstado,
    reclutador: Reclutador,
    servicio: Servicio,
) -> PostulacionCreada:
    encuentro = solicitud.encuentro.a_entidad() if solicitud.encuentro else None
    p = servicio.cambiar_estado(reclutador.id, postulacion_id, solicitud.estado, encuentro)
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
        cargo_traducido=d.cargo_traducido,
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


@router_reclutador.post(
    "/postulaciones/{postulacion_id}/analisis/traduccion", response_model=AnalisisSalida
)
def traducir_analisis(
    postulacion_id: int,
    reclutador: Reclutador,
    servicio: Servicio,
    analisis: ServicioDeAnalisis,
) -> AnalisisSalida:
    """Versión en inglés de un análisis guardado solo en español (RNF-03)."""
    servicio.obtener_para_reclutador(reclutador.id, postulacion_id)
    return AnalisisSalida.desde(analisis.traducir(postulacion_id))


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
