"""Pruebas del formato único de errores y de los logs (T05).

Usan solo datos ficticios (Constitución 7.9).
"""

import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

from app.interfaces.api.errors import (
    CABECERA_TRAZA,
    ErrorAplicacion,
    FiltroDatosPersonales,
    enmascarar,
    registrar_manejadores,
)
from app.main import app as app_principal

CORREO_FICTICIO = "ana.prueba@ejemplo.test"


class DatosRegistro(BaseModel):
    correo: str
    edad: int


def _app_de_prueba() -> FastAPI:
    app = FastAPI()
    registrar_manejadores(app)

    @app.get("/controlado")
    def controlado():
        raise ErrorAplicacion("CORREO_YA_REGISTRADO", "El correo ya está registrado.", 409)

    @app.get("/inesperado")
    def inesperado():
        # Simula un error de base de datos cuyo mensaje trae un dato personal.
        raise RuntimeError(f"duplicate key (correo)=({CORREO_FICTICIO}) already exists")

    @app.post("/registro")
    def registro(datos: DatosRegistro):
        return {"ok": True}

    return app


@pytest.fixture
def cliente() -> TestClient:
    # Modo estricto: si una excepción llegara al servidor, la prueba fallaría.
    return TestClient(_app_de_prueba())


@pytest.fixture
def logs(caplog):
    # El logger "perfilrapido" no propaga a la raíz; se conecta caplog directamente.
    logger = logging.getLogger("perfilrapido")
    logger.addHandler(caplog.handler)
    caplog.handler.addFilter(FiltroDatosPersonales())
    caplog.set_level(logging.INFO, logger="perfilrapido")
    yield caplog
    logger.removeHandler(caplog.handler)


def _assert_formato(respuesta, estado, codigo):
    assert respuesta.status_code == estado
    error = respuesta.json()["error"]
    assert error["codigo"] == codigo
    assert error["mensaje"]
    assert error["traza_id"] == respuesta.headers[CABECERA_TRAZA]
    return error


def test_error_controlado_usa_el_formato_unico(cliente):
    error = _assert_formato(cliente.get("/controlado"), 409, "CORREO_YA_REGISTRADO")

    assert error["mensaje"] == "El correo ya está registrado."


def test_error_inesperado_no_expone_trazas_ni_datos_personales(cliente, logs):
    respuesta = cliente.get("/inesperado")

    error = _assert_formato(respuesta, 500, "ERROR_INTERNO")
    assert CORREO_FICTICIO not in respuesta.text
    assert "Traceback" not in respuesta.text
    assert "RuntimeError" not in respuesta.text
    # El log permite encontrar el error por su traza, sin el dato personal.
    assert error["traza_id"] in logs.text
    assert "RuntimeError" in logs.text
    assert CORREO_FICTICIO not in logs.text


def test_error_de_validacion_indica_campos_sin_repetir_valores(cliente):
    respuesta = cliente.post("/registro", json={"correo": CORREO_FICTICIO, "edad": "treinta"})

    error = _assert_formato(respuesta, 422, "DATOS_INVALIDOS")
    assert error["campos"] == ["body.edad"]
    assert CORREO_FICTICIO not in respuesta.text
    assert "treinta" not in respuesta.text


def test_ruta_inexistente_en_la_api_usa_el_formato_unico():
    respuesta = TestClient(app_principal).get("/no-existe")

    _assert_formato(respuesta, 404, "NO_ENCONTRADO")


def test_respuestas_correctas_tambien_llevan_identificador_de_traza():
    respuesta = TestClient(app_principal).get("/openapi.json")

    assert respuesta.status_code == 200
    assert respuesta.headers[CABECERA_TRAZA]


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        (f"usuario {CORREO_FICTICIO} creado", "usuario [correo] creado"),
        ("teléfono 300 123 4567", "teléfono [numero]"),
        ("documento 1020304050", "documento [numero]"),
        ("postulación 42 creada", "postulación 42 creada"),
    ],
)
def test_enmascara_datos_personales_en_los_logs(texto, esperado):
    assert enmascarar(texto) == esperado
