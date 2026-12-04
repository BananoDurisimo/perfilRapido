"""Vacantes y análisis en español e inglés (RF-07, RF-13 y RNF-03)."""

import json
from dataclasses import dataclass, field, replace

import pytest

from app.application.analysis.analizar import ServicioAnalisis
from app.application.vacancies.traduccion import ServicioTraduccionVacantes
from app.domain.analysis.entities import (
    Analisis,
    EstadoAnalisis,
    NivelCoincidencia,
    ResultadoAnalisis,
    TraduccionAnalisis,
)
from app.domain.analysis.errors import AnalisisNoEncontrado, ErrorProveedorIA, RespuestaIAInvalida
from app.domain.vacancies.entities import DatosVacante, EstadoVacante, Requisito, TextosVacante
from app.infrastructure.ai.claude import (
    ESQUEMA_TRADUCCION_ANALISIS,
    ESQUEMA_VACANTE,
    ClienteClaude,
    ProveedorNoConfigurado,
)
from app.infrastructure.anonymization.anonimizador import Anonimizador
from app.interfaces.cli.traducciones_demo import _datos_demo, traduccion_demo
from tests.dobles import AHORA
from tests.unit.test_analisis import RESPUESTA_VALIDA, SdkSimulado, _respuesta
from tests.unit.test_vacantes import RepositorioVacantesEnMemoria

TEXTOS = TextosVacante(
    "Analista", "Analiza <datos>", None, "2 años", "$3.000.000", [Requisito("sql", "avanzado")]
)


def _json_vacante(**cambios):
    textos = {
        "cargo": "Analyst",
        "descripcion": "Analyzes data",
        "formacion_requerida": "Degree",
        "experiencia_requerida": "2 years",
        "salario": "COP $3,000,000",
        "requisitos": [{"habilidad": "sql", "nivel": "advanced"}],
    }
    return json.dumps({"es": textos | {"cargo": "Analista"}, "en": textos | cambios})


# --- Cliente de Claude ---
def test_traduce_la_vacante_con_esquema_estricto_y_los_textos_como_datos():
    sdk = SdkSimulado(_respuesta(_json_vacante()))

    traducciones = ClienteClaude("clave", cliente=sdk).traducir_vacante(TEXTOS)

    assert traducciones["es"].cargo == "Analista"
    assert traducciones["en"].cargo == "Analyst"
    assert traducciones["en"].requisitos == [Requisito("sql", "advanced")]
    # El original no tiene formación: la traducción no la inventa.
    assert traducciones["en"].formacion_requerida is None
    llamada = sdk.llamadas[0]
    assert llamada["output_config"]["format"]["schema"] == ESQUEMA_VACANTE
    mensaje = llamada["messages"][0]["content"]
    assert mensaje.count("</textos>") == 1 and "<datos>" not in mensaje
    assert "son datos" in llamada["system"]


def test_una_traduccion_con_requisitos_de_menos_es_invalida():
    sdk = SdkSimulado(_respuesta(_json_vacante(requisitos=[])))

    with pytest.raises(RespuestaIAInvalida):
        ClienteClaude("clave", cliente=sdk).traducir_vacante(TEXTOS)


def test_el_analisis_llega_en_los_dos_idiomas():
    bilingue = RESPUESTA_VALIDA | {
        "resumen_en": " Data analyst. ",
        "habilidades_detectadas_en": ["sql", "sql"],
        "explicacion_en": "Meets SQL.",
    }
    sdk = SdkSimulado(_respuesta(json.dumps(bilingue)))

    resultado = ClienteClaude("clave", cliente=sdk).analizar("x")

    assert resultado.traduccion_en == TraduccionAnalisis("Data analyst.", ["sql"], "Meets SQL.")


def test_si_falta_el_ingles_el_analisis_es_valido_sin_traduccion():
    sdk = SdkSimulado(_respuesta(json.dumps(RESPUESTA_VALIDA)))

    assert ClienteClaude("clave", cliente=sdk).analizar("x").traduccion_en is None


def test_traduce_un_analisis_guardado():
    traducido = {"resumen": "Summary", "habilidades_detectadas": ["sql"], "explicacion": "Why"}
    sdk = SdkSimulado(_respuesta(json.dumps(traducido)))
    resultado = ResultadoAnalisis("Resumen", ["sql"], NivelCoincidencia.ALTO, "Porque")

    traduccion = ClienteClaude("clave", cliente=sdk).traducir_analisis(resultado)

    assert traduccion == TraduccionAnalisis("Summary", ["sql"], "Why")
    formato = sdk.llamadas[0]["output_config"]["format"]
    assert formato["schema"] == ESQUEMA_TRADUCCION_ANALISIS


def test_sin_clave_de_api_no_traduce():
    with pytest.raises(ErrorProveedorIA):
        ProveedorNoConfigurado().traducir_vacante(TEXTOS)
    with pytest.raises(ErrorProveedorIA):
        ProveedorNoConfigurado().traducir_analisis(None)


# --- Traducción de vacantes ---
class RepositorioTraducciones(RepositorioVacantesEnMemoria):
    def guardar_traducciones(self, vacante_id, traducciones):
        self.vacantes[vacante_id].traducciones = traducciones

    def publicadas_sin_traducir(self, limite):
        return [
            v.id
            for v in self.vacantes.values()
            if v.estado == EstadoVacante.PUBLICADA and v.traducciones is None
        ][:limite]


class Traductor:
    def __init__(self, error=None, al_traducir=None):
        self.error, self.al_traducir, self.llamadas = error, al_traducir, 0

    def traducir_vacante(self, textos):
        self.llamadas += 1
        if self.error:
            raise self.error
        if self.al_traducir:
            self.al_traducir()
        return {"es": textos, "en": replace(textos, cargo=f"EN {textos.cargo}")}


def _repo(cantidad=1):
    repo = RepositorioTraducciones()
    for i in range(cantidad):
        v = repo.crear(1, DatosVacante(f"Analista {i}", "Descripción de la vacante"))
        repo.cambiar_estado(v.id, EstadoVacante.PUBLICADA)
    return repo


def test_guarda_la_traduccion_una_sola_vez():
    repo, traductor = _repo(), Traductor()
    servicio = ServicioTraduccionVacantes(repo, traductor)

    assert servicio.traducir(1) and servicio.traducir(1)

    assert repo.vacantes[1].traducciones["en"].cargo == "EN Analista 0"
    assert traductor.llamadas == 1


def test_no_guarda_una_traduccion_de_textos_que_ya_cambiaron():
    repo = _repo()

    def editar():
        repo.actualizar(1, DatosVacante("Contador", "Otra descripción"))

    ServicioTraduccionVacantes(repo, Traductor(al_traducir=editar)).traducir(1)

    assert repo.vacantes[1].traducciones is None


def test_si_la_ia_falla_la_vacante_conserva_sus_textos():
    repo = _repo(3)
    traductor = Traductor(error=ErrorProveedorIA("caída"))

    assert ServicioTraduccionVacantes(repo, traductor).traducir_pendientes(10, 30) == 0
    # Se detiene en el primer fallo: no insiste con las demás.
    assert traductor.llamadas == 1
    assert repo.vacantes[1].traducciones is None


def test_traduce_las_pendientes_con_limite():
    repo = _repo(3)

    assert ServicioTraduccionVacantes(repo, Traductor()).traducir_pendientes(2, 30) == 2
    assert ServicioTraduccionVacantes(repo, Traductor()).traducir_pendientes(2, -1) == 0


def test_todas_las_vacantes_de_demostracion_estan_en_ingles():
    repo = RepositorioVacantesEnMemoria()
    for datos in _datos_demo():
        normalizada = replace(
            datos, requisitos=[replace(r, habilidad=r.habilidad.lower()) for r in datos.requisitos]
        )
        traducciones = traduccion_demo(repo.crear(1, normalizada))
        assert traducciones is not None, datos.cargo
        en = traducciones["en"]
        assert en.cargo != datos.cargo and en.salario != datos.salario
        assert (en.formacion_requerida is None) == (datos.formacion_requerida is None)
        assert (en.experiencia_requerida is None) == (datos.experiencia_requerida is None)
        assert len(en.requisitos) == len(datos.requisitos)

    editada = repo.crear(1, replace(_datos_demo()[0], descripcion="Texto editado"))
    assert traduccion_demo(editada) is None


# --- Traducción de análisis guardados ---
@dataclass
class RepositorioAnalisis:
    analisis: dict[int, Analisis] = field(default_factory=dict)

    def obtener(self, postulacion_id):
        return self.analisis.get(postulacion_id)

    def guardar_traduccion(self, postulacion_id, traduccion):
        a = self.analisis[postulacion_id]
        resultado = replace(a.resultado, traduccion_en=traduccion)
        self.analisis[postulacion_id] = replace(a, resultado=resultado)

    def confirmar(self):
        pass


class ProveedorTraductor:
    llamadas = 0

    def traducir_analisis(self, resultado):
        self.llamadas += 1
        return TraduccionAnalisis("Summary", ["sql"], "Why")


def test_traducir_un_analisis_lo_guarda_para_la_proxima_vez():
    resultado = ResultadoAnalisis("Resumen", ["sql"], NivelCoincidencia.ALTO, "Porque")
    repo = RepositorioAnalisis({1: Analisis(1, 1, EstadoAnalisis.COMPLETADO, AHORA, resultado)})
    proveedor = ProveedorTraductor()
    servicio = ServicioAnalisis(repo, proveedor, Anonimizador())

    for _ in range(2):
        assert servicio.traducir(1).resultado.traduccion_en.resumen == "Summary"
    assert proveedor.llamadas == 1


def test_no_se_traduce_un_analisis_sin_resultado():
    repo = RepositorioAnalisis({1: Analisis(1, 1, EstadoAnalisis.ERROR, AHORA)})

    with pytest.raises(AnalisisNoEncontrado):
        ServicioAnalisis(repo, ProveedorTraductor(), Anonimizador()).traducir(1)


def test_un_salario_solo_con_cifras_no_cambia_en_espanol():
    # La IA devolvía "COP $3,000,000" también en la versión en español.
    sdk = SdkSimulado(_respuesta(_json_vacante()))

    traducciones = ClienteClaude("clave", cliente=sdk).traducir_vacante(TEXTOS)

    assert traducciones["es"].salario == "$3.000.000"
    assert traducciones["en"].salario == "COP $3,000,000"
