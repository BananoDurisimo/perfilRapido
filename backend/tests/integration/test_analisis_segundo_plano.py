"""Análisis en segundo plano contra PostgreSQL (T17: RF-15, RNF-01, CP-16)."""

import threading
import time
from urllib.parse import quote
from uuid import uuid4

import httpx
import pytest
import uvicorn
from sqlalchemy import text

from app.domain.analysis.entities import (
    NivelCoincidencia,
    ResultadoAnalisis,
    TraduccionAnalisis,
)
from app.domain.analysis.errors import ErrorProveedorIA
from app.interfaces.api.dependencies import obtener_proveedor_ia
from app.main import app
from tests.fixtures.documentos import crear_pdf
from tests.integration.conftest import requiere_base

pytestmark = requiere_base

RESULTADO = ResultadoAnalisis(
    "Analista con experiencia en SQL.", ["sql"], NivelCoincidencia.ALTO, "Cumple SQL."
)


class ClaudeSimulado:
    """Proveedor de IA de prueba: responde (o falla) y puede tardar."""

    def __init__(self, respuestas: list, demora: float = 0) -> None:
        self.respuestas, self.demora, self.llamadas = list(respuestas), demora, 0

    def analizar(self, mensaje: str) -> ResultadoAnalisis:
        self.llamadas += 1
        time.sleep(self.demora)
        respuesta = self.respuestas.pop(0) if len(self.respuestas) > 1 else self.respuestas[0]
        if isinstance(respuesta, Exception):
            raise respuesta
        return respuesta


@pytest.fixture
def usar_claude():
    def _usar(proveedor: ClaudeSimulado) -> ClaudeSimulado:
        app.dependency_overrides[obtener_proveedor_ia] = lambda: proveedor
        return proveedor

    yield _usar
    app.dependency_overrides.pop(obtener_proveedor_ia, None)


@pytest.fixture
def escenario(cliente, crear_cuenta, autenticar):
    """Reclutador con una vacante publicada y un candidato con hoja de vida."""
    correo_r = f"reclutador-{uuid4().hex[:8]}@ejemplo.test"
    correo_c = f"candidato-{uuid4().hex[:8]}@ejemplo.test"
    crear_cuenta(correo_r, rol="reclutador")
    crear_cuenta(correo_c)
    reclutador, candidato = autenticar(correo_r), autenticar(correo_c)
    vacante = cliente.post(
        "/reclutador/vacantes",
        headers=reclutador,
        json={
            "cargo": "Analista de datos",
            "descripcion": "Vacante ficticia de prueba.",
            "requisitos": [{"habilidad": "SQL"}],
        },
    ).json()["id"]
    cliente.post(f"/reclutador/vacantes/{vacante}/publicar", headers=reclutador)
    cliente.put(
        "/candidato/hoja-de-vida",
        content=crear_pdf(["Experiencia", "Analista de datos", "Habilidades", "SQL"]),
        headers=candidato | {"X-Nombre-Archivo": quote("hoja.pdf")},
    )
    return reclutador, candidato, vacante


def test_el_analisis_se_completa_y_el_reclutador_lo_revisa(
    cliente, escenario, usar_claude, base_migrada
):
    reclutador, candidato, vacante = escenario
    claude = usar_claude(ClaudeSimulado([RESULTADO]))

    creada = cliente.post(
        "/candidato/postulaciones", headers=candidato, json={"vacante_id": vacante}
    )

    postulacion_id = creada.json()["id"]
    assert claude.llamadas == 1
    listado = cliente.get(f"/reclutador/vacantes/{vacante}/postulaciones", headers=reclutador)
    assert listado.json()[0]["estado_analisis"] == "completado"
    assert listado.json()[0]["nivel_coincidencia"] == "alto"

    detalle = cliente.get(f"/reclutador/postulaciones/{postulacion_id}", headers=reclutador).json()
    assert detalle["analisis"]["resumen"] == RESULTADO.resumen
    assert detalle["analisis"]["explicacion"] == "Cumple SQL."
    assert detalle["habilidades"] == ["sql"]
    # El candidato no ve el análisis (RF-12).
    propia = cliente.get(f"/candidato/postulaciones/{postulacion_id}", headers=candidato).json()
    assert "analisis" not in propia and "nivel_coincidencia" not in propia


def test_un_analisis_con_error_se_puede_reintentar(cliente, escenario, usar_claude):
    reclutador, candidato, vacante = escenario
    usar_claude(ClaudeSimulado([ErrorProveedorIA("caída"), RESULTADO]))

    postulacion_id = cliente.post(
        "/candidato/postulaciones", headers=candidato, json={"vacante_id": vacante}
    ).json()["id"]
    detalle = cliente.get(f"/reclutador/postulaciones/{postulacion_id}", headers=reclutador)
    assert detalle.json()["analisis"]["estado"] == "error"
    assert detalle.json()["analisis"]["reintentable"] is True

    reintento = cliente.post(
        f"/reclutador/postulaciones/{postulacion_id}/analisis/reintentar", headers=reclutador
    )
    assert reintento.status_code == 202

    detalle = cliente.get(f"/reclutador/postulaciones/{postulacion_id}", headers=reclutador)
    assert detalle.json()["analisis"]["estado"] == "completado"
    otra_vez = cliente.post(
        f"/reclutador/postulaciones/{postulacion_id}/analisis/reintentar", headers=reclutador
    )
    assert otra_vez.status_code == 409


def test_cp16_la_postulacion_responde_en_menos_de_2_segundos(escenario, usar_claude, base_migrada):
    _, candidato, vacante = escenario
    usar_claude(ClaudeSimulado([RESULTADO], demora=3))

    # Servidor real: TestClient esperaría a las tareas en segundo plano antes de responder.
    servidor = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=0, log_level="warning"))
    hilo = threading.Thread(target=servidor.run, daemon=True)
    hilo.start()
    while not servidor.started:
        time.sleep(0.05)
    puerto = servidor.servers[0].sockets[0].getsockname()[1]
    try:
        inicio = time.perf_counter()
        respuesta = httpx.post(
            f"http://127.0.0.1:{puerto}/candidato/postulaciones",
            headers=candidato,
            json={"vacante_id": vacante},
            timeout=10,
        )
        duracion = time.perf_counter() - inicio

        assert respuesta.status_code == 201
        assert duracion < 2, f"La postulación tardó {duracion:.2f} s"

        postulacion_id = respuesta.json()["id"]
        estado = None
        for _ in range(100):
            with base_migrada.connect() as conexion:
                estado = conexion.execute(
                    text("SELECT estado FROM analisis WHERE postulacion_id = :p"),
                    {"p": postulacion_id},
                ).scalar_one()
            if estado == "completado":
                break
            time.sleep(0.1)
        assert estado == "completado"
    finally:
        servidor.should_exit = True
        hilo.join(timeout=5)


def test_resumen_del_reclutador(cliente, escenario, usar_claude):
    reclutador, candidato, vacante = escenario
    usar_claude(ClaudeSimulado([RESULTADO]))
    cliente.post("/candidato/postulaciones", headers=candidato, json={"vacante_id": vacante})

    resumen = cliente.get("/reclutador/resumen", headers=reclutador)

    assert resumen.status_code == 200
    datos = resumen.json()
    assert datos["vacantes_por_estado"] == {"publicada": 1}
    assert datos["postulaciones_por_estado"] == {"recibida": 1}
    assert datos["analisis_por_nivel"] == {"alto": 1}
    assert datos["analisis_pendientes"] == 0
    assert cliente.get("/reclutador/resumen", headers=candidato).status_code == 403


def test_un_perfil_para_revisar_sale_del_resumen_al_cambiar_su_estado(
    cliente, escenario, usar_claude, base_migrada
):
    reclutador, candidato, vacante = escenario
    usar_claude(ClaudeSimulado([RESULTADO]))
    postulacion_id = cliente.post(
        "/candidato/postulaciones", headers=candidato, json={"vacante_id": vacante}
    ).json()["id"]
    with base_migrada.begin() as conexion:
        conexion.execute(
            text(
                "UPDATE candidato SET requiere_revision = true WHERE id = "
                "(SELECT candidato_id FROM postulacion WHERE id = :p)"
            ),
            {"p": postulacion_id},
        )
    resumen = cliente.get("/reclutador/resumen", headers=reclutador).json()
    assert resumen["perfiles_en_revision"] == 1

    cambio = cliente.put(
        f"/reclutador/postulaciones/{postulacion_id}/estado",
        headers=reclutador,
        json={"estado": "en_revision"},
    )

    assert cambio.status_code == 200
    resumen = cliente.get("/reclutador/resumen", headers=reclutador).json()
    assert resumen["perfiles_en_revision"] == 0
    # La marca se conserva en el detalle.
    detalle = cliente.get(f"/reclutador/postulaciones/{postulacion_id}", headers=reclutador)
    assert detalle.json()["requiere_revision"] is True


def test_un_analisis_anterior_se_traduce_cuando_se_pide(cliente, escenario, usar_claude):
    reclutador, candidato, vacante = escenario
    claude = usar_claude(ClaudeSimulado([RESULTADO]))
    claude.traducir_analisis = lambda r: TraduccionAnalisis("Analyst.", ["sql"], "Meets SQL.")
    postulacion_id = cliente.post(
        "/candidato/postulaciones", headers=candidato, json={"vacante_id": vacante}
    ).json()["id"]
    ruta = f"/reclutador/postulaciones/{postulacion_id}"
    antes = cliente.get(ruta, headers=reclutador).json()["analisis"]
    assert antes["traduccion_en"] is None

    traducido = cliente.post(f"{ruta}/analisis/traduccion", headers=reclutador)

    assert traducido.status_code == 200
    despues = cliente.get(ruta, headers=reclutador).json()["analisis"]
    assert despues["traduccion_en"]["resumen"] == "Analyst."
    assert despues["resumen"] == RESULTADO.resumen
    assert despues["fecha_actualizacion"] == antes["fecha_actualizacion"]
    assert cliente.post(f"{ruta}/analisis/traduccion", headers=candidato).status_code == 403
