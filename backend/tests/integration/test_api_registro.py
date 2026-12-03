"""Pruebas de los endpoints de registro y verificación contra PostgreSQL (T06).

CP-01, CP-02 y CP-03 de extremo a extremo en la API, con el envío de correo
reemplazado por uno en memoria. Necesitan DATABASE_URL; sin ella se omiten.
"""

import os
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.infrastructure.database.session import obtener_engine
from app.interfaces.api.dependencies import obtener_enviador_correo
from app.main import app

pytestmark = pytest.mark.skipif(
    not os.environ.get("DATABASE_URL"), reason="Requiere DATABASE_URL con PostgreSQL"
)


class CorreoEnMemoria:
    def __init__(self) -> None:
        self.enlaces: list[str] = []

    def enviar_verificacion(self, nombre: str, correo: str, enlace: str) -> None:
        self.enlaces.append(enlace)

    def ultimo_token(self) -> str:
        return parse_qs(urlparse(self.enlaces[-1]).query)["token"][0]


@pytest.fixture(scope="module", autouse=True)
def base_de_datos():
    config = Config(toml_file=str(Path(__file__).parents[2] / "pyproject.toml"))
    command.upgrade(config, "head")
    yield
    obtener_engine().dispose()
    command.downgrade(config, "base")


@pytest.fixture
def correo():
    enviador = CorreoEnMemoria()
    app.dependency_overrides[obtener_enviador_correo] = lambda: enviador
    yield enviador
    app.dependency_overrides.clear()


@pytest.fixture
def cliente():
    return TestClient(app)


def _registro(correo: str, **cambios) -> dict:
    return {
        "nombre": "Ana Prueba",
        "correo": correo,
        "contrasena": "clave-segura-123",
        "acepta_politica": True,
    } | cambios


def _consultar(sql: str, **parametros):
    with obtener_engine().connect() as conexion:
        return conexion.execute(text(sql), parametros).one()


def test_cp01_registro_valido(cliente, correo):
    respuesta = cliente.post("/auth/registro", json=_registro("cp01@ejemplo.test"))

    assert respuesta.status_code == 201
    assert respuesta.json()["correo_enviado"] is True
    assert len(correo.enlaces) == 1
    estado, verificado, version = _consultar(
        "SELECT u.estado, u.correo_verificado, a.version_politica FROM usuario u "
        "JOIN candidato c ON c.usuario_id = u.id JOIN autorizacion a ON a.candidato_id = c.id "
        "WHERE u.correo = :correo",
        correo="cp01@ejemplo.test",
    )
    assert (estado, verificado, version) == ("pendiente_verificacion", False, "1.1")


def test_cp02_sin_aceptar_la_politica_no_se_crea_la_cuenta(cliente, correo):
    respuesta = cliente.post(
        "/auth/registro", json=_registro("cp02@ejemplo.test", acepta_politica=False)
    )

    assert respuesta.status_code == 400
    assert respuesta.json()["error"]["codigo"] == "POLITICA_NO_ACEPTADA"
    (cantidad,) = _consultar(
        "SELECT count(*) FROM usuario WHERE correo = :correo", correo="cp02@ejemplo.test"
    )
    assert cantidad == 0
    assert correo.enlaces == []


def test_correo_duplicado(cliente, correo):
    cliente.post("/auth/registro", json=_registro("duplicado@ejemplo.test"))

    respuesta = cliente.post("/auth/registro", json=_registro("DUPLICADO@ejemplo.test"))

    assert respuesta.status_code == 409
    assert respuesta.json()["error"]["codigo"] == "CORREO_YA_REGISTRADO"


def test_cp03_la_cuenta_solo_se_activa_con_el_enlace_valido(cliente, correo):
    cliente.post("/auth/registro", json=_registro("cp03@ejemplo.test"))

    invalido = cliente.post("/auth/verificar-correo", json={"token": "x" * 43})
    assert invalido.status_code == 400
    assert invalido.json()["error"]["codigo"] == "ENLACE_INVALIDO"
    (estado,) = _consultar(
        "SELECT estado FROM usuario WHERE correo = :correo", correo="cp03@ejemplo.test"
    )
    assert estado == "pendiente_verificacion"

    valido = cliente.post("/auth/verificar-correo", json={"token": correo.ultimo_token()})
    assert valido.status_code == 200
    (estado,) = _consultar(
        "SELECT estado FROM usuario WHERE correo = :correo", correo="cp03@ejemplo.test"
    )
    assert estado == "activo"

    reutilizado = cliente.post("/auth/verificar-correo", json={"token": correo.ultimo_token()})
    assert reutilizado.status_code == 400


def test_reenvio_responde_igual_exista_o_no_la_cuenta(cliente, correo):
    cliente.post("/auth/registro", json=_registro("reenvio@ejemplo.test"))

    existe = cliente.post("/auth/reenviar-verificacion", json={"correo": "reenvio@ejemplo.test"})
    no_existe = cliente.post("/auth/reenviar-verificacion", json={"correo": "nadie@ejemplo.test"})

    assert existe.status_code == no_existe.status_code == 202
    assert existe.json() == no_existe.json()
    assert len(correo.enlaces) == 2


def test_el_registro_no_acepta_campos_de_atributos_protegidos(cliente, correo):
    # Campos extra se ignoran: no se guardan ni se devuelven (RF-01).
    respuesta = cliente.post(
        "/auth/registro",
        json=_registro("extra@ejemplo.test", genero="femenino", fecha_nacimiento="1990-01-01"),
    )

    assert respuesta.status_code == 201
    assert "genero" not in respuesta.text
