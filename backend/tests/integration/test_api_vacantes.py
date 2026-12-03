"""Vacantes contra PostgreSQL (T10: CP-06).

Criterio de finalización: los candidatos solo ven vacantes publicadas.
"""

from urllib.parse import quote
from uuid import uuid4

import pytest

from app.infrastructure.ai.simulado import ProveedorSimulado
from app.interfaces.api.dependencies import obtener_proveedor_ia
from app.main import app
from tests.fixtures.documentos import crear_pdf
from tests.integration.conftest import requiere_base

pytestmark = requiere_base

VACANTE = {
    "cargo": "Analista de datos",
    "descripcion": "Análisis de información comercial y tableros.",
    "formacion_requerida": "Profesional en estadística o afines",
    "experiencia_requerida": "2 años",
    "requisitos": [{"habilidad": "Python", "nivel": "avanzado"}, {"habilidad": "SQL"}],
}


@pytest.fixture
def reclutador(crear_cuenta, autenticar):
    # Correos únicos por prueba: la base se conserva entre las pruebas del módulo.
    correo = f"reclutador-{uuid4().hex[:8]}@ejemplo.test"
    crear_cuenta(correo, rol="reclutador")
    return autenticar(correo)


@pytest.fixture
def candidato(crear_cuenta, autenticar):
    correo = f"candidato-{uuid4().hex[:8]}@ejemplo.test"
    crear_cuenta(correo)
    return autenticar(correo)


def test_cp06_publicar_una_vacante_la_hace_visible_para_candidatos(cliente, reclutador, candidato):
    creada = cliente.post("/reclutador/vacantes", headers=reclutador, json=VACANTE)
    assert creada.status_code == 201
    vacante = creada.json()
    assert vacante["estado"] == "borrador"
    assert vacante["requisitos"] == [
        {"habilidad": "python", "nivel": "avanzado"},
        {"habilidad": "sql", "nivel": None},
    ]

    # En borrador no la ve el candidato.
    assert cliente.get(f"/vacantes/{vacante['id']}", headers=candidato).status_code == 404
    ids = [v["id"] for v in cliente.get("/vacantes", headers=candidato).json()]
    assert vacante["id"] not in ids

    publicada = cliente.post(f"/reclutador/vacantes/{vacante['id']}/publicar", headers=reclutador)
    assert publicada.json()["estado"] == "publicada"

    assert cliente.get(f"/vacantes/{vacante['id']}", headers=candidato).status_code == 200
    ids = [v["id"] for v in cliente.get("/vacantes", headers=candidato).json()]
    assert vacante["id"] in ids


def test_el_resumen_de_la_oferta_se_guarda_y_se_modifica(cliente, reclutador, candidato):
    resumen = {
        "salario": "$3.500.000 mensuales",
        "tipo_contrato": "termino_indefinido",
        "jornada": "tiempo_completo",
        "modalidad": "hibrido",
    }
    creada = cliente.post("/reclutador/vacantes", headers=reclutador, json=VACANTE | resumen).json()
    assert {campo: creada[campo] for campo in resumen} == resumen

    cliente.post(f"/reclutador/vacantes/{creada['id']}/publicar", headers=reclutador)
    cliente.put(
        f"/reclutador/vacantes/{creada['id']}",
        headers=reclutador,
        json=VACANTE | resumen | {"modalidad": "presencial"},
    )
    vista = cliente.get(f"/vacantes/{creada['id']}", headers=candidato).json()
    assert vista["modalidad"] == "presencial"


def test_el_resumen_es_opcional_y_rechaza_valores_desconocidos(cliente, reclutador):
    sin_resumen = cliente.post("/reclutador/vacantes", headers=reclutador, json=VACANTE).json()
    assert sin_resumen["modalidad"] is None

    invalida = cliente.post(
        "/reclutador/vacantes", headers=reclutador, json=VACANTE | {"modalidad": "lunar"}
    )
    assert invalida.is_client_error


def test_destacadas_es_publico_y_solo_muestra_publicadas_recientes(cliente, reclutador):
    borrador = cliente.post("/reclutador/vacantes", headers=reclutador, json=VACANTE).json()
    ids = []
    for _ in range(6):
        v = cliente.post("/reclutador/vacantes", headers=reclutador, json=VACANTE).json()
        cliente.post(f"/reclutador/vacantes/{v['id']}/publicar", headers=reclutador)
        ids.append(v["id"])

    respuesta = cliente.get("/vacantes/destacadas")  # Sin cabecera Authorization.

    assert respuesta.status_code == 200
    destacadas = [v["id"] for v in respuesta.json()]
    assert destacadas == sorted(ids, reverse=True)[:5]
    assert borrador["id"] not in destacadas
    # No expone quién publica la vacante ni sus requisitos.
    assert set(respuesta.json()[0]) == {
        "id",
        "cargo",
        "descripcion",
        "salario",
        "tipo_contrato",
        "jornada",
        "modalidad",
        "traducciones",
    }
    # El resto de las vacantes sigue exigiendo sesión.
    assert cliente.get("/vacantes").status_code == 401


def test_busqueda_por_palabra_clave_y_habilidad(cliente, reclutador, candidato):
    vacante = cliente.post(
        "/reclutador/vacantes",
        headers=reclutador,
        json=VACANTE | {"cargo": "Ingeniero de software", "requisitos": [{"habilidad": "Kotlin"}]},
    ).json()
    cliente.post(f"/reclutador/vacantes/{vacante['id']}/publicar", headers=reclutador)

    por_cargo = cliente.get("/vacantes", params={"q": "ingeniero"}, headers=candidato).json()
    por_habilidad = cliente.get("/vacantes", params={"q": "KOTLIN"}, headers=candidato).json()
    sin_resultado = cliente.get("/vacantes", params={"q": "astronauta"}, headers=candidato).json()
    comodin = cliente.get("/vacantes", params={"q": "%"}, headers=candidato).json()

    assert vacante["id"] in [v["id"] for v in por_cargo]
    assert vacante["id"] in [v["id"] for v in por_habilidad]
    assert sin_resultado == []
    assert comodin == []  # El % se busca literalmente, no como comodín.


def test_cerrar_oculta_la_vacante_y_no_se_puede_eliminar(cliente, reclutador, candidato):
    vacante = cliente.post("/reclutador/vacantes", headers=reclutador, json=VACANTE).json()
    cliente.post(f"/reclutador/vacantes/{vacante['id']}/publicar", headers=reclutador)

    cerrada = cliente.post(f"/reclutador/vacantes/{vacante['id']}/cerrar", headers=reclutador)

    assert cerrada.json()["estado"] == "cerrada"
    assert cliente.get(f"/vacantes/{vacante['id']}", headers=candidato).status_code == 404
    eliminar = cliente.delete(f"/reclutador/vacantes/{vacante['id']}", headers=reclutador)
    assert eliminar.status_code == 409


def test_modificar_y_eliminar_un_borrador(cliente, reclutador):
    vacante = cliente.post("/reclutador/vacantes", headers=reclutador, json=VACANTE).json()

    modificada = cliente.put(
        f"/reclutador/vacantes/{vacante['id']}",
        headers=reclutador,
        json=VACANTE | {"cargo": "Analista senior", "requisitos": [{"habilidad": "Power BI"}]},
    )
    assert modificada.json()["cargo"] == "Analista senior"
    assert modificada.json()["requisitos"] == [{"habilidad": "power bi", "nivel": None}]

    assert (
        cliente.delete(f"/reclutador/vacantes/{vacante['id']}", headers=reclutador).status_code
        == 204
    )
    assert (
        cliente.get(f"/reclutador/vacantes/{vacante['id']}", headers=reclutador).status_code == 404
    )


def test_un_candidato_no_gestiona_vacantes(cliente, candidato):
    assert cliente.post("/reclutador/vacantes", headers=candidato, json=VACANTE).status_code == 403


def test_un_reclutador_no_ve_las_vacantes_de_otro(cliente, reclutador, crear_cuenta, autenticar):
    vacante = cliente.post("/reclutador/vacantes", headers=reclutador, json=VACANTE).json()
    crear_cuenta("otro-reclutador@ejemplo.test", rol="reclutador")
    otro = autenticar("otro-reclutador@ejemplo.test")

    assert cliente.get(f"/reclutador/vacantes/{vacante['id']}", headers=otro).status_code == 404
    assert (
        cliente.post(f"/reclutador/vacantes/{vacante['id']}/publicar", headers=otro).status_code
        == 404
    )


@pytest.fixture
def con_traductor():
    app.dependency_overrides[obtener_proveedor_ia] = lambda: ProveedorSimulado()
    yield
    app.dependency_overrides.pop(obtener_proveedor_ia, None)


def test_la_vacante_se_traduce_en_segundo_plano_y_al_editarla(
    cliente, reclutador, candidato, con_traductor
):
    creada = cliente.post("/reclutador/vacantes", headers=reclutador, json=VACANTE).json()
    ruta = f"/reclutador/vacantes/{creada['id']}"
    cliente.post(f"{ruta}/publicar", headers=reclutador)

    vista = cliente.get(f"/vacantes/{creada['id']}", headers=candidato).json()
    assert vista["cargo"] == "Analista de datos"
    assert vista["traducciones"]["en"]["cargo"] == "[EN] Analista de datos"
    assert vista["traducciones"]["es"]["requisitos"] == vista["requisitos"]

    cliente.put(ruta, headers=reclutador, json=VACANTE | {"cargo": "Estadístico"})
    editada = cliente.get(f"/vacantes/{creada['id']}", headers=candidato).json()
    assert editada["traducciones"]["en"]["cargo"] == "[EN] Estadístico"


def test_sin_traductor_la_vacante_funciona_con_sus_textos(cliente, reclutador):
    creada = cliente.post("/reclutador/vacantes", headers=reclutador, json=VACANTE).json()

    vista = cliente.get(f"/reclutador/vacantes/{creada['id']}", headers=reclutador).json()

    assert vista["traducciones"] is None


def test_con_hoja_de_vida_las_vacantes_afines_van_primero(cliente, reclutador, candidato):
    ids = []
    for cargo, habilidad in (("Apicultor", "Colmenas"), ("Astrónomo", "Telescopios")):
        v = cliente.post(
            "/reclutador/vacantes",
            headers=reclutador,
            json={
                "cargo": cargo,
                "descripcion": "Vacante ficticia de prueba.",
                "requisitos": [{"habilidad": habilidad}],
            },
        ).json()
        cliente.post(f"/reclutador/vacantes/{v['id']}/publicar", headers=reclutador)
        ids.append(v["id"])
    # Sin hoja de vida: la más reciente primero y ninguna recomendada.
    antes = cliente.get("/vacantes", headers=candidato).json()
    assert antes[0]["id"] == ids[1] and not any(v["recomendada"] for v in antes)

    respuesta = cliente.put(
        "/candidato/hoja-de-vida",
        content=crear_pdf(["Experiencia", "Apicultor", "Habilidades", "Colmenas"]),
        headers=candidato | {"X-Nombre-Archivo": quote("hoja.pdf")},
    )
    assert respuesta.status_code == 200, respuesta.text

    despues = cliente.get("/vacantes", headers=candidato).json()
    assert despues[0]["id"] == ids[0] and despues[0]["recomendada"] is True
    assert {v["id"] for v in despues} == {v["id"] for v in antes}
