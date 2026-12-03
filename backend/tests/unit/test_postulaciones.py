"""Pruebas de los casos de uso de postulaciones (T15: CP-09 y CP-10)."""

from dataclasses import dataclass, field, replace
from datetime import timedelta

import pytest

from app.application.job_applications.postulaciones import ServicioPostulaciones
from app.domain.audit.entities import Operacion
from app.domain.errors import AccesoDenegado
from app.domain.job_applications.entities import (
    EstadoPostulacion,
    Postulacion,
    PostulacionDelCandidato,
)
from app.domain.job_applications.errors import (
    PostulacionDuplicada,
    SinHojaDeVida,
    VacanteNoPublicada,
)
from app.domain.vacancies.entities import DatosVacante, EstadoVacante
from app.domain.vacancies.errors import VacanteNoEncontrada
from tests.dobles import AHORA, RelojFijo, RepositorioCandidatosEnMemoria
from tests.unit.test_perfil import AuditorEnMemoria
from tests.unit.test_vacantes import RepositorioVacantesEnMemoria

CANDIDATO_A, CANDIDATO_B, RECLUTADOR = 1, 2, 50


@dataclass
class RepositorioPostulacionesEnMemoria:
    vacantes: RepositorioVacantesEnMemoria
    postulaciones: dict[int, Postulacion] = field(default_factory=dict)
    actividad: dict[int, object] = field(default_factory=dict)
    novedades: dict[int, object] = field(default_factory=dict)

    def crear(self, candidato_id, vacante_id):
        if any(
            p.candidato_id == candidato_id and p.vacante_id == vacante_id
            for p in self.postulaciones.values()
        ):
            raise PostulacionDuplicada()
        p = Postulacion(
            len(self.postulaciones) + 1, candidato_id, vacante_id, EstadoPostulacion.RECIBIDA, AHORA
        )
        self.postulaciones[p.id] = p
        return p

    def obtener(self, postulacion_id):
        return self.postulaciones.get(postulacion_id)

    def listar_del_candidato(self, candidato_id):
        return [
            PostulacionDelCandidato(
                p.id, p.vacante_id, self.vacantes.vacantes[p.vacante_id].cargo, p.estado, p.fecha
            )
            for p in self.postulaciones.values()
            if p.candidato_id == candidato_id
        ]

    def listar_de_vacante(self, vacante_id, estado=None):
        return [p for p in self.postulaciones.values() if p.vacante_id == vacante_id]

    def listar_de_reclutador(self, reclutador_id):
        return [
            p
            for p in self.postulaciones.values()
            if self.vacantes.vacantes[p.vacante_id].reclutador_id == reclutador_id
        ]

    def cambiar_estado(self, postulacion_id, estado, momento):
        self.postulaciones[postulacion_id] = replace(
            self.postulaciones[postulacion_id], estado=estado
        )
        self.novedades[postulacion_id] = momento

    def contar_novedades(self, candidato_id):
        return sum(1 for p in self.novedades if self.postulaciones[p].candidato_id == candidato_id)

    def marcar_novedades_vistas(self, candidato_id, ids):
        for p in ids:
            if p in self.novedades and self.postulaciones[p].candidato_id == candidato_id:
                del self.novedades[p]

    def registrar_actividad(self, candidato_id, momento):
        self.actividad[candidato_id] = momento

    def confirmar(self):
        pass


@pytest.fixture
def vacantes():
    repo = RepositorioVacantesEnMemoria()
    publicada = repo.crear(RECLUTADOR, DatosVacante("Analista", "Descripción de la vacante"))
    repo.cambiar_estado(publicada.id, EstadoVacante.PUBLICADA)
    repo.crear(RECLUTADOR, DatosVacante("Borrador", "Descripción del borrador"))
    return repo


@pytest.fixture
def candidatos():
    repo = RepositorioCandidatosEnMemoria()
    for usuario_id in (CANDIDATO_A, CANDIDATO_B):
        repo.agregar_candidato(usuario_id)
        repo.perfiles[usuario_id] = replace(
            repo.perfiles[usuario_id], fecha_carga_hoja_de_vida=AHORA
        )
    return repo


@pytest.fixture
def auditor():
    return AuditorEnMemoria()


@pytest.fixture
def postulaciones(vacantes):
    return RepositorioPostulacionesEnMemoria(vacantes)


@pytest.fixture
def reloj():
    return RelojFijo(AHORA + timedelta(days=1))


@pytest.fixture
def servicio(postulaciones, candidatos, vacantes, auditor, reloj):
    return ServicioPostulaciones(postulaciones, candidatos, vacantes, auditor, reloj)


def test_postularse_crea_la_postulacion_recibida_y_registra_actividad(
    servicio, postulaciones, auditor
):
    postulacion = servicio.postularse(CANDIDATO_A, 1)

    assert postulacion.estado == EstadoPostulacion.RECIBIDA
    assert postulaciones.actividad[1001] == AHORA + timedelta(days=1)
    assert auditor.registros == [(CANDIDATO_A, Operacion.CREACION, "postulacion:1")]


def test_cp09_no_se_puede_postular_dos_veces(servicio):
    servicio.postularse(CANDIDATO_A, 1)

    with pytest.raises(PostulacionDuplicada):
        servicio.postularse(CANDIDATO_A, 1)


def test_sin_hoja_de_vida_no_se_postula(servicio, candidatos):
    candidatos.perfiles[CANDIDATO_A] = replace(
        candidatos.perfiles[CANDIDATO_A], fecha_carga_hoja_de_vida=None
    )

    with pytest.raises(SinHojaDeVida):
        servicio.postularse(CANDIDATO_A, 1)


def test_no_se_postula_a_una_vacante_no_publicada_o_inexistente(servicio):
    with pytest.raises(VacanteNoPublicada):
        servicio.postularse(CANDIDATO_A, 2)
    with pytest.raises(VacanteNoEncontrada):
        servicio.postularse(CANDIDATO_A, 99)


def test_cp10_un_candidato_no_ve_postulaciones_ajenas(servicio):
    postulacion = servicio.postularse(CANDIDATO_A, 1)

    assert servicio.obtener_del_candidato(CANDIDATO_A, postulacion.id).cargo == "Analista"
    with pytest.raises(AccesoDenegado):
        servicio.obtener_del_candidato(CANDIDATO_B, postulacion.id)
    assert servicio.listar_del_candidato(CANDIDATO_B) == []


def test_el_reclutador_cambia_el_estado_de_postulaciones_de_sus_vacantes(servicio, auditor):
    postulacion = servicio.postularse(CANDIDATO_A, 1)

    actualizada = servicio.cambiar_estado(RECLUTADOR, postulacion.id, EstadoPostulacion.EN_REVISION)

    assert actualizada.estado == EstadoPostulacion.EN_REVISION
    assert auditor.registros[-1] == (RECLUTADOR, Operacion.MODIFICACION, "postulacion:1")


def test_otro_reclutador_no_gestiona_postulaciones_ajenas(servicio):
    postulacion = servicio.postularse(CANDIDATO_A, 1)

    with pytest.raises(VacanteNoEncontrada):
        servicio.cambiar_estado(99, postulacion.id, EstadoPostulacion.SELECCIONADA)
    with pytest.raises(VacanteNoEncontrada):
        servicio.listar_de_vacante(99, 1)


def test_un_cambio_de_estado_es_novedad_hasta_que_el_candidato_lo_ve(servicio, postulaciones):
    postulacion = servicio.postularse(CANDIDATO_A, 1)
    assert servicio.contar_novedades(CANDIDATO_A) == 0

    servicio.cambiar_estado(RECLUTADOR, postulacion.id, EstadoPostulacion.EN_REVISION)

    assert servicio.contar_novedades(CANDIDATO_A) == 1
    assert servicio.contar_novedades(CANDIDATO_B) == 0
    assert postulaciones.novedades[postulacion.id] == AHORA + timedelta(days=1)

    servicio.marcar_novedades_vistas(CANDIDATO_B, [postulacion.id])  # Ajena: no la afecta.
    assert servicio.contar_novedades(CANDIDATO_A) == 1
    servicio.marcar_novedades_vistas(CANDIDATO_A, [postulacion.id])
    assert servicio.contar_novedades(CANDIDATO_A) == 0


def test_guardar_el_mismo_estado_no_es_una_novedad(servicio):
    postulacion = servicio.postularse(CANDIDATO_A, 1)

    servicio.cambiar_estado(RECLUTADOR, postulacion.id, EstadoPostulacion.RECIBIDA)

    assert servicio.contar_novedades(CANDIDATO_A) == 0


def test_el_reclutador_lista_las_de_todas_sus_vacantes_y_queda_auditado(servicio, auditor):
    postulacion = servicio.postularse(CANDIDATO_A, 1)

    assert [p.id for p in servicio.listar_de_reclutador(RECLUTADOR)] == [postulacion.id]
    assert auditor.registros[-1] == (
        RECLUTADOR,
        Operacion.CONSULTA,
        f"reclutador_postulaciones:{RECLUTADOR}",
    )
    assert servicio.listar_de_reclutador(99) == []
