"""Pruebas de los casos de uso de postulaciones (T15: CP-09 y CP-10)."""

from dataclasses import dataclass, field, replace
from datetime import date, time, timedelta

import pytest

from app.application.job_applications.postulaciones import ServicioPostulaciones
from app.domain.audit.entities import Operacion
from app.domain.errors import AccesoDenegado
from app.domain.job_applications.entities import (
    DetallePostulacion,
    Encuentro,
    EstadoPostulacion,
    Postulacion,
    PostulacionDelCandidato,
)
from app.domain.job_applications.errors import (
    CorreoDeEstadoNoEnviado,
    EncuentroEnElPasado,
    EncuentroRequerido,
    PostulacionDuplicada,
    SinHojaDeVida,
    VacanteNoPublicada,
)
from app.domain.vacancies.entities import DatosVacante, EstadoVacante
from app.domain.vacancies.errors import VacanteNoEncontrada
from tests.dobles import AHORA, CorreoEnMemoria, RelojFijo, RepositorioCandidatosEnMemoria
from tests.unit.test_perfil import AuditorEnMemoria
from tests.unit.test_vacantes import RepositorioVacantesEnMemoria

CANDIDATO_A, CANDIDATO_B, RECLUTADOR = 1, 2, 50


@dataclass
class RepositorioPostulacionesEnMemoria:
    vacantes: RepositorioVacantesEnMemoria
    postulaciones: dict[int, Postulacion] = field(default_factory=dict)
    actividad: dict[int, object] = field(default_factory=dict)
    novedades: dict[int, object] = field(default_factory=dict)
    citaciones: dict[int, object] = field(default_factory=dict)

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

    def obtener(self, postulacion_id, bloquear=False):
        return self.postulaciones.get(postulacion_id)

    def listar_del_candidato(self, candidato_id):
        return [
            PostulacionDelCandidato(
                p.id,
                p.vacante_id,
                self.vacantes.vacantes[p.vacante_id].cargo,
                p.estado,
                p.fecha,
                citacion=self.citaciones.get(p.id),
            )
            for p in self.postulaciones.values()
            if p.candidato_id == candidato_id
        ]

    def listar_de_vacante(self, vacante_id, estado=None, limite=500, desplazamiento=0):
        return [p for p in self.postulaciones.values() if p.vacante_id == vacante_id]

    def listar_de_reclutador(self, reclutador_id, limite=500, desplazamiento=0):
        return [
            p
            for p in self.postulaciones.values()
            if self.vacantes.vacantes[p.vacante_id].reclutador_id == reclutador_id
        ]

    def detalle(self, postulacion_id):
        p = self.postulaciones[postulacion_id]
        cargo = self.vacantes.vacantes[p.vacante_id].cargo
        return DetallePostulacion(
            p, cargo, "Ana Prueba", "ana@ejemplo.test", None, None, None, None
        )

    def cambiar_estado(self, postulacion_id, estado, momento, citacion=None):
        self.citaciones[postulacion_id] = citacion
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
def correo():
    return CorreoEnMemoria()


@pytest.fixture
def servicio(postulaciones, candidatos, vacantes, auditor, reloj, correo):
    return ServicioPostulaciones(
        postulaciones,
        candidatos,
        vacantes,
        auditor,
        reloj,
        correo,
        "https://app.ejemplo.test/postulaciones",
    )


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


# El reloj de las pruebas marca el 02-12-2026 a las 7:00 a. m. en Colombia.
ENCUENTRO = Encuentro("Calle 10 # 5-20, oficina 301", date(2026, 12, 2), time(7, 1), "3001112233")


def test_al_seleccionar_se_envia_el_correo_con_el_encuentro(servicio, correo):
    postulacion = servicio.postularse(CANDIDATO_A, 1)

    servicio.cambiar_estado(RECLUTADOR, postulacion.id, EstadoPostulacion.SELECCIONADA, ENCUENTRO)

    assert correo.enviados == [("Ana Prueba", "ana@ejemplo.test", "Analista", ENCUENTRO)]


def test_el_candidato_ve_la_misma_citacion_del_correo(servicio, correo):
    postulacion = servicio.postularse(CANDIDATO_A, 1)

    servicio.cambiar_estado(RECLUTADOR, postulacion.id, EstadoPostulacion.SELECCIONADA, ENCUENTRO)
    [vista] = servicio.listar_del_candidato(CANDIDATO_A)

    assert vista.citacion == ENCUENTRO == correo.enviados[0][3]


def test_si_deja_de_estar_seleccionada_la_citacion_se_borra(servicio, correo):
    postulacion = servicio.postularse(CANDIDATO_A, 1)
    servicio.cambiar_estado(RECLUTADOR, postulacion.id, EstadoPostulacion.SELECCIONADA, ENCUENTRO)

    servicio.cambiar_estado(RECLUTADOR, postulacion.id, EstadoPostulacion.NO_SELECCIONADA)

    assert servicio.listar_del_candidato(CANDIDATO_A)[0].citacion is None


def test_al_no_seleccionar_se_envia_el_correo_una_sola_vez(servicio, correo):
    postulacion = servicio.postularse(CANDIDATO_A, 1)

    for _ in range(2):  # Guardar el mismo estado no repite el correo.
        servicio.cambiar_estado(RECLUTADOR, postulacion.id, EstadoPostulacion.NO_SELECCIONADA)

    assert correo.enviados == [("Ana Prueba", "ana@ejemplo.test", "Analista")]


@pytest.mark.parametrize("estado", [EstadoPostulacion.EN_REVISION, EstadoPostulacion.RECIBIDA])
def test_los_demas_estados_no_envian_correo(servicio, correo, estado):
    postulacion = servicio.postularse(CANDIDATO_A, 1)

    servicio.cambiar_estado(RECLUTADOR, postulacion.id, estado)

    assert correo.enviados == []


@pytest.mark.parametrize(
    ("encuentro", "error"),
    [
        (None, EncuentroRequerido),
        (replace(ENCUENTRO, hora=time(7, 0)), EncuentroEnElPasado),
    ],
)
def test_para_seleccionar_se_exige_un_encuentro_futuro(servicio, correo, encuentro, error):
    postulacion = servicio.postularse(CANDIDATO_A, 1)

    with pytest.raises(error):
        servicio.cambiar_estado(
            RECLUTADOR, postulacion.id, EstadoPostulacion.SELECCIONADA, encuentro
        )

    assert correo.enviados == []


def test_si_falla_el_correo_el_estado_no_cambia(servicio, correo, postulaciones, auditor):
    postulacion = servicio.postularse(CANDIDATO_A, 1)
    correo.falla = True

    with pytest.raises(CorreoDeEstadoNoEnviado):
        servicio.cambiar_estado(RECLUTADOR, postulacion.id, EstadoPostulacion.NO_SELECCIONADA)

    assert postulaciones.obtener(postulacion.id).estado == EstadoPostulacion.RECIBIDA
    assert servicio.contar_novedades(CANDIDATO_A) == 0
    assert auditor.registros[-1][1] == Operacion.CREACION


def test_otro_reclutador_no_envia_correos_de_postulaciones_ajenas(servicio, correo):
    postulacion = servicio.postularse(CANDIDATO_A, 1)

    with pytest.raises(VacanteNoEncontrada):
        servicio.cambiar_estado(99, postulacion.id, EstadoPostulacion.NO_SELECCIONADA)

    assert correo.enviados == []
