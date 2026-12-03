"""Orden de las vacantes según el perfil del candidato (RF-07)."""

from dataclasses import replace

from app.application.vacancies.gestion import ServicioVacantes
from app.domain.candidates.entities import DatosPerfil
from app.domain.vacancies.afinidad import ordenar_por_perfil, puntaje, raices
from app.domain.vacancies.entities import (
    DatosVacante,
    EstadoVacante,
    Requisito,
    TextosVacante,
    Vacante,
)
from app.interfaces.cli import datos_demo, vacantes_demo
from tests.dobles import AHORA, RepositorioCandidatosEnMemoria
from tests.unit.test_vacantes import RepositorioVacantesEnMemoria


def _vacante(id_, cargo, *habilidades, descripcion="Descripción de la oferta", traducciones=None):
    return Vacante(
        id_,
        1,
        cargo,
        descripcion,
        None,
        None,
        EstadoVacante.PUBLICADA,
        AHORA,
        [Requisito(h) for h in habilidades],
        traducciones=traducciones,
    )


PERFIL = DatosPerfil(
    experiencia="3 años como analista de datos con tableros en Power BI.",
    habilidades=["SQL", "Python", "Power BI"],
)


def test_las_mas_afines_van_primero_y_ninguna_se_oculta():
    chef = _vacante(1, "Chef de cocina", "diseño de menús")
    datos = _vacante(2, "Analista de datos", "sql", "power bi", "python")
    backend = _vacante(3, "Desarrollador backend", "python", "docker")

    ordenadas = ordenar_por_perfil([chef, datos, backend], PERFIL)

    assert [(v.id, recomendada) for v, recomendada in ordenadas] == [
        (2, True),
        (3, False),
        (1, False),
    ]


def test_sin_perfil_se_conserva_el_orden():
    vacantes = [_vacante(1, "Chef"), _vacante(2, "Analista de datos", "sql")]

    assert ordenar_por_perfil(vacantes, None) == [(v, False) for v in vacantes]


def test_a_igual_afinidad_se_conserva_el_orden_por_fecha():
    vacantes = [_vacante(i, "Chef de cocina", "diseño de menús") for i in (9, 5, 1)]

    assert [v.id for v, _ in ordenar_por_perfil(vacantes, PERFIL)] == [9, 5, 1]


def test_un_perfil_vacio_no_recomienda_nada():
    assert puntaje(DatosPerfil(), _vacante(1, "Analista", "sql")) == 0


def test_iguala_tildes_genero_numero_y_derivados():
    assert raices("Enfermero(a)") == raices("ENFERMERAS")
    assert raices("Desarrolladora") == raices("desarrollo")
    assert raices("de la y con") == set()


def test_un_perfil_en_ingles_encuentra_la_oferta_traducida():
    en = TextosVacante(
        "Emergency Room Nurse", "Patient care", requisitos=[Requisito("patient safety")]
    )
    vacante = _vacante(1, "Enfermera de urgencias", "seguridad del paciente")
    perfil = DatosPerfil(experiencia="Nurse in the emergency room", habilidades=["Patient safety"])

    traducida = replace(vacante, traducciones={"es": vacante.textos, "en": en})

    assert puntaje(perfil, traducida) > 0.8 > 0.2 > puntaje(perfil, vacante)


def test_con_los_datos_de_demostracion_cada_perfil_ve_primero_su_oficio():
    ofertas = [v.datos for v in datos_demo.VACANTES if v.estado == "publicada"]
    ofertas += [datos for _, datos in vacantes_demo.VACANTES]
    vacantes = [
        _vacante(i, d.cargo, *(r.habilidad for r in d.requisitos), descripcion=d.descripcion)
        for i, d in enumerate(ofertas)
    ]
    primera = {
        c.usuario: ordenar_por_perfil(vacantes, c.perfil)[0][0].cargo for c in datos_demo.CANDIDATOS
    }

    assert primera["valentina.rios"] == "Analista de datos"
    assert primera["santiago.morales"] == "Desarrollador backend Python"
    assert primera["camila.herrera"] == "Diseñador UX/UI"
    assert primera["juanpablo.castro"] == "Contador junior"
    assert primera["daniela.vargas"] == "Desarrolladora frontend React"


def test_el_servicio_ordena_solo_si_hay_hoja_de_vida():
    vacantes, candidatos = RepositorioVacantesEnMemoria(), RepositorioCandidatosEnMemoria()
    servicio = ServicioVacantes(vacantes, candidatos)
    for cargo in ("Chef de cocina", "Analista de datos"):
        v = servicio.crear(1, DatosVacante(cargo, "Descripción de la oferta", requisitos=[]))
        servicio.publicar(1, v.id)
    candidatos.agregar_candidato(7)
    candidatos.perfiles[7] = replace(candidatos.perfiles[7], datos=PERFIL)

    sin_hoja = servicio.buscar_para_usuario(7)
    candidatos.perfiles[7] = replace(candidatos.perfiles[7], fecha_carga_hoja_de_vida=AHORA)
    con_hoja = servicio.buscar_para_usuario(7)

    assert [v.cargo for v, _ in sin_hoja] == ["Chef de cocina", "Analista de datos"]
    assert [v.cargo for v, _ in con_hoja] == ["Analista de datos", "Chef de cocina"]
    # Un reclutador (sin perfil) ve el orden normal.
    assert [v.cargo for v, _ in servicio.buscar_para_usuario(99)] == [
        "Chef de cocina",
        "Analista de datos",
    ]
