"""Endpoints de vacantes (T10).

- `/reclutador/vacantes`: el reclutador gestiona sus vacantes (RF-06).
- `/vacantes`: cualquier usuario con sesión consulta y busca las publicadas (RF-07).
- `/vacantes/destacadas`: sin sesión, las más recientes para la página de inicio (RF-07).
"""

from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Query, status

from app.application.vacancies.gestion import ServicioVacantes
from app.domain.analysis.ports import ProveedorIA
from app.domain.users.entities import NombreRol, Usuario
from app.domain.vacancies.entities import DatosVacante, EstadoVacante, Requisito
from app.interfaces.api.dependencies import obtener_proveedor_ia, obtener_servicio_vacantes
from app.interfaces.api.schemas.vacantes import SolicitudVacante, VacanteDestacada, VacanteSalida
from app.interfaces.api.seguridad import UsuarioActual, requerir_rol
from app.interfaces.api.tareas import ejecutar_traduccion_vacante

Servicio = Annotated[ServicioVacantes, Depends(obtener_servicio_vacantes)]
Proveedor = Annotated[ProveedorIA, Depends(obtener_proveedor_ia)]
Reclutador = Annotated[Usuario, Depends(requerir_rol(NombreRol.RECLUTADOR))]

router_reclutador = APIRouter(prefix="/reclutador/vacantes", tags=["Vacantes (reclutador)"])
router_publico = APIRouter(prefix="/vacantes", tags=["Vacantes publicadas"])


def _datos(solicitud: SolicitudVacante) -> DatosVacante:
    return DatosVacante(
        cargo=solicitud.cargo,
        descripcion=solicitud.descripcion,
        formacion_requerida=solicitud.formacion_requerida,
        experiencia_requerida=solicitud.experiencia_requerida,
        requisitos=[Requisito(r.habilidad, r.nivel) for r in solicitud.requisitos],
        salario=solicitud.salario,
        tipo_contrato=solicitud.tipo_contrato,
        jornada=solicitud.jornada,
        modalidad=solicitud.modalidad,
    )


# --- Reclutador (RF-06) ---


@router_reclutador.get("", response_model=list[VacanteSalida])
def listar_mis_vacantes(
    reclutador: Reclutador, servicio: Servicio, estado: EstadoVacante | None = None
) -> list[VacanteSalida]:
    return [VacanteSalida.desde(v) for v in servicio.listar_del_reclutador(reclutador.id, estado)]


@router_reclutador.post("", status_code=status.HTTP_201_CREATED, response_model=VacanteSalida)
def crear_vacante(
    solicitud: SolicitudVacante,
    reclutador: Reclutador,
    servicio: Servicio,
    proveedor: Proveedor,
    tareas: BackgroundTasks,
) -> VacanteSalida:
    vacante = servicio.crear(reclutador.id, _datos(solicitud))
    tareas.add_task(ejecutar_traduccion_vacante, vacante.id, proveedor)
    return VacanteSalida.desde(vacante)


@router_reclutador.get("/{vacante_id}", response_model=VacanteSalida)
def ver_mi_vacante(vacante_id: int, reclutador: Reclutador, servicio: Servicio) -> VacanteSalida:
    return VacanteSalida.desde(servicio.obtener_del_reclutador(reclutador.id, vacante_id))


@router_reclutador.put("/{vacante_id}", response_model=VacanteSalida)
def modificar_vacante(
    vacante_id: int,
    solicitud: SolicitudVacante,
    reclutador: Reclutador,
    servicio: Servicio,
    proveedor: Proveedor,
    tareas: BackgroundTasks,
) -> VacanteSalida:
    vacante = servicio.modificar(reclutador.id, vacante_id, _datos(solicitud))
    tareas.add_task(ejecutar_traduccion_vacante, vacante.id, proveedor)
    return VacanteSalida.desde(vacante)


@router_reclutador.post("/{vacante_id}/publicar", response_model=VacanteSalida)
def publicar_vacante(
    vacante_id: int,
    reclutador: Reclutador,
    servicio: Servicio,
    proveedor: Proveedor,
    tareas: BackgroundTasks,
) -> VacanteSalida:
    vacante = servicio.publicar(reclutador.id, vacante_id)
    # No hace nada si ya está traducida; si antes falló, lo vuelve a intentar.
    tareas.add_task(ejecutar_traduccion_vacante, vacante.id, proveedor)
    return VacanteSalida.desde(vacante)


@router_reclutador.post("/{vacante_id}/cerrar", response_model=VacanteSalida)
def cerrar_vacante(vacante_id: int, reclutador: Reclutador, servicio: Servicio) -> VacanteSalida:
    return VacanteSalida.desde(servicio.cerrar(reclutador.id, vacante_id))


@router_reclutador.delete("/{vacante_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_vacante(vacante_id: int, reclutador: Reclutador, servicio: Servicio) -> None:
    servicio.eliminar(reclutador.id, vacante_id)


# --- Consulta de publicadas (RF-07) ---


@router_publico.get("", response_model=list[VacanteSalida])
def buscar_vacantes(
    usuario: UsuarioActual,
    servicio: Servicio,
    q: Annotated[str | None, Query(max_length=100, description="Palabra clave")] = None,
) -> list[VacanteSalida]:
    return [
        VacanteSalida.desde(v, recomendada)
        for v, recomendada in servicio.buscar_para_usuario(usuario.id, q)
    ]


# Antes de "/{vacante_id}": si no, "destacadas" se leería como un id.
@router_publico.get("/destacadas", response_model=list[VacanteDestacada])
def listar_vacantes_destacadas(servicio: Servicio) -> list[VacanteDestacada]:
    return [VacanteDestacada.desde(v) for v in servicio.listar_destacadas()]


@router_publico.get("/{vacante_id}", response_model=VacanteSalida)
def ver_vacante(vacante_id: int, _: UsuarioActual, servicio: Servicio) -> VacanteSalida:
    return VacanteSalida.desde(servicio.obtener_publicada(vacante_id))
