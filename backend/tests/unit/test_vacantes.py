"""Pruebas de los casos de uso de vacantes (T10)."""

from dataclasses import dataclass, field, replace

import pytest

from app.application.vacancies.gestion import ServicioVacantes
from app.domain.vacancies.entities import (
    DatosVacante,
    EstadoVacante,
    Jornada,
    Modalidad,
    Requisito,
    TipoContrato,
    Vacante,
    normalizar_requisitos,
)
from app.domain.vacancies.errors import TransicionNoPermitida, VacanteNoEncontrada
from tests.dobles import AHORA

RECLUTADOR = 10
OTRO_RECLUTADOR = 20


@dataclass
class RepositorioVacantesEnMemoria:
    vacantes: dict[int, Vacante] = field(default_factory=dict)

    def crear(self, reclutador_id, datos):
        vacante = Vacante(
            len(self.vacantes) + 1,
            reclutador_id,
            datos.cargo,
            datos.descripcion,
            datos.formacion_requerida,
            datos.experiencia_requerida,
            EstadoVacante.BORRADOR,
            AHORA,
            list(datos.requisitos),
            datos.salario,
            datos.tipo_contrato,
            datos.jornada,
            datos.modalidad,
        )
        self.vacantes[vacante.id] = vacante
        return replace(vacante)

    def obtener(self, vacante_id):
        vacante = self.vacantes.get(vacante_id)
        return replace(vacante) if vacante else None

    def actualizar(self, vacante_id, datos):
        v = self.vacantes[vacante_id]
        v.cargo, v.descripcion, v.requisitos = datos.cargo, datos.descripcion, datos.requisitos

    def cambiar_estado(self, vacante_id, estado):
        self.vacantes[vacante_id].estado = estado

    def eliminar(self, vacante_id):
        del self.vacantes[vacante_id]

    def listar_de_reclutador(self, reclutador_id, estado=None):
        return [
            v
            for v in self.vacantes.values()
            if v.reclutador_id == reclutador_id and (estado is None or v.estado == estado)
        ]

    def buscar_publicadas(self, palabra_clave=None, limite=None):
        publicadas = [v for v in self.vacantes.values() if v.estado == EstadoVacante.PUBLICADA]
        if palabra_clave:
            palabra = palabra_clave.lower()
            publicadas = [v for v in publicadas if palabra in v.cargo.lower()]
        return publicadas[:limite]

    def confirmar(self):
        pass


@pytest.fixture
def repo():
    return RepositorioVacantesEnMemoria()


@pytest.fixture
def servicio(repo):
    return ServicioVacantes(repo)


def _datos(**cambios):
    base = {
        "cargo": " Analista de datos ",
        "descripcion": "Análisis de información comercial.",
        "requisitos": [Requisito("Python", "avanzado"), Requisito(" python "), Requisito("SQL")],
    }
    return DatosVacante(**(base | cambios))


def test_una_vacante_nueva_queda_en_borrador_y_limpia_sus_datos(servicio):
    vacante = servicio.crear(RECLUTADOR, _datos())

    assert vacante.estado == EstadoVacante.BORRADOR
    assert vacante.cargo == "Analista de datos"
    assert vacante.requisitos == [Requisito("python", None), Requisito("sql", None)]


def test_guarda_el_resumen_de_la_oferta(servicio):
    vacante = servicio.crear(
        RECLUTADOR,
        _datos(
            salario="  $3.000.000  ",
            tipo_contrato=TipoContrato.TERMINO_FIJO,
            jornada=Jornada.TIEMPO_COMPLETO,
            modalidad=Modalidad.HIBRIDO,
        ),
    )

    assert vacante.salario == "$3.000.000"
    assert vacante.tipo_contrato == TipoContrato.TERMINO_FIJO
    assert vacante.jornada == Jornada.TIEMPO_COMPLETO
    assert vacante.modalidad == Modalidad.HIBRIDO


def test_un_salario_en_blanco_queda_sin_valor(servicio):
    assert servicio.crear(RECLUTADOR, _datos(salario="   ")).salario is None


def test_destacadas_son_maximo_cinco_y_solo_publicadas(servicio):
    servicio.crear(RECLUTADOR, _datos())  # Borrador: no aparece.
    publicadas = [servicio.crear(RECLUTADOR, _datos()) for _ in range(6)]
    for v in publicadas:
        servicio.publicar(RECLUTADOR, v.id)

    destacadas = servicio.listar_destacadas()

    assert len(destacadas) == 5
    assert {v.id for v in destacadas} <= {v.id for v in publicadas}


def test_normalizar_requisitos_quita_vacios_y_repetidos():
    requisitos = [
        Requisito("Excel  Avanzado", "alto"),
        Requisito("  "),
        Requisito("excel avanzado"),
    ]

    assert normalizar_requisitos(requisitos) == [Requisito("excel avanzado", None)]


def test_cp06_publicar_hace_visible_la_vacante_para_candidatos(servicio):
    vacante = servicio.crear(RECLUTADOR, _datos())
    assert servicio.buscar_publicadas() == []

    servicio.publicar(RECLUTADOR, vacante.id)

    assert [v.id for v in servicio.buscar_publicadas()] == [vacante.id]
    assert servicio.obtener_publicada(vacante.id).estado == EstadoVacante.PUBLICADA


def test_los_candidatos_no_ven_borradores_ni_cerradas(servicio):
    borrador = servicio.crear(RECLUTADOR, _datos())
    cerrada = servicio.crear(RECLUTADOR, _datos())
    servicio.publicar(RECLUTADOR, cerrada.id)
    servicio.cerrar(RECLUTADOR, cerrada.id)

    for vacante in (borrador, cerrada):
        with pytest.raises(VacanteNoEncontrada):
            servicio.obtener_publicada(vacante.id)
    assert servicio.buscar_publicadas() == []


def test_un_reclutador_no_gestiona_vacantes_de_otro(servicio):
    vacante = servicio.crear(OTRO_RECLUTADOR, _datos())

    with pytest.raises(VacanteNoEncontrada):
        servicio.publicar(RECLUTADOR, vacante.id)
    assert servicio.listar_del_reclutador(RECLUTADOR) == []


def test_transiciones_no_permitidas(servicio):
    vacante = servicio.crear(RECLUTADOR, _datos())

    with pytest.raises(TransicionNoPermitida):
        servicio.cerrar(RECLUTADOR, vacante.id)
    servicio.publicar(RECLUTADOR, vacante.id)
    with pytest.raises(TransicionNoPermitida):
        servicio.publicar(RECLUTADOR, vacante.id)
    with pytest.raises(TransicionNoPermitida):
        servicio.eliminar(RECLUTADOR, vacante.id)
    servicio.cerrar(RECLUTADOR, vacante.id)
    with pytest.raises(TransicionNoPermitida):
        servicio.modificar(RECLUTADOR, vacante.id, _datos())
    # Una vacante cerrada se puede volver a publicar.
    assert servicio.publicar(RECLUTADOR, vacante.id).estado == EstadoVacante.PUBLICADA


def test_eliminar_un_borrador(servicio):
    vacante = servicio.crear(RECLUTADOR, _datos())

    servicio.eliminar(RECLUTADOR, vacante.id)

    assert servicio.listar_del_reclutador(RECLUTADOR) == []


def test_modificar_reemplaza_datos_y_requisitos(servicio):
    vacante = servicio.crear(RECLUTADOR, _datos())

    modificada = servicio.modificar(
        RECLUTADOR, vacante.id, _datos(cargo="Científico de datos", requisitos=[Requisito("R")])
    )

    assert modificada.cargo == "Científico de datos"
    assert modificada.requisitos == [Requisito("r")]


def test_busqueda_por_palabra_clave(servicio):
    a = servicio.crear(RECLUTADOR, _datos(cargo="Desarrollador backend"))
    b = servicio.crear(RECLUTADOR, _datos(cargo="Contador"))
    for v in (a, b):
        servicio.publicar(RECLUTADOR, v.id)

    assert [v.id for v in servicio.buscar_publicadas("  backend ")] == [a.id]
    assert len(servicio.buscar_publicadas("   ")) == 2
