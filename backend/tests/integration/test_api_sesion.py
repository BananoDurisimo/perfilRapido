"""Pruebas de inicio de sesión, renovación y acceso por rol contra PostgreSQL (T07).

CP-03 y CP-04 en la API, límite de intentos y acceso con el token. Necesitan
DATABASE_URL; sin ella se omiten.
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
from app.infrastructure.security.contrasenas import HasherArgon2
from app.interfaces.api.dependencies import obtener_enviador_correo
from app.main import app

pytestmark = pytest.mark.skipif(
    not os.environ.get("DATABASE_URL"), reason="Requiere DATABASE_URL con PostgreSQL"
)

CONTRASENA = "clave-segura-123"


@pytest.fixture(scope="module", autouse=True)
def base_de_datos():
    config = Config(toml_file=str(Path(__file__).parents[2] / "pyproject.toml"))
    command.upgrade(config, "head")
    yield
    obtener_engine().dispose()
    command.downgrade(config, "base")


@pytest.fixture(scope="module")
def hash_contrasena():
    return HasherArgon2().hashear(CONTRASENA)


@pytest.fixture
def crear_usuario(hash_contrasena):
    """Inserta un usuario ficticio con el rol y el estado indicados."""

    def _crear(correo: str, rol: str = "candidato", estado: str = "activo") -> int:
        with obtener_engine().begin() as conexion:
            usuario_id = conexion.execute(
                text(
                    "INSERT INTO usuario (nombre, correo, contrasena_hash, rol_id, estado, "
                    "correo_verificado) SELECT 'Usuario Prueba', :correo, :hash, id, :estado, "
                    ":verificado FROM rol WHERE nombre = :rol RETURNING id"
                ),
                {
                    "correo": correo,
                    "hash": hash_contrasena,
                    "estado": estado,
                    "verificado": estado == "activo",
                    "rol": rol,
                },
            ).scalar_one()
            if rol == "candidato":
                conexion.execute(
                    text(
                        "INSERT INTO candidato (usuario_id, fecha_ultima_actividad) "
                        "VALUES (:u, now() - interval '30 days')"
                    ),
                    {"u": usuario_id},
                )
        return usuario_id

    return _crear


@pytest.fixture
def cliente():
    return TestClient(app)


def _login(cliente, correo, contrasena=CONTRASENA):
    return cliente.post("/auth/login", json={"correo": correo, "contrasena": contrasena})


def test_cp04_contrasena_incorrecta(cliente, crear_usuario):
    crear_usuario("cp04@ejemplo.test")

    respuesta = _login(cliente, "cp04@ejemplo.test", "otra-clave")

    assert respuesta.status_code == 401
    assert respuesta.json()["error"]["codigo"] == "CREDENCIALES_INVALIDAS"


def test_cp03_ingresar_sin_verificar_el_correo(cliente, crear_usuario):
    crear_usuario("cp03-login@ejemplo.test", estado="pendiente_verificacion")

    respuesta = _login(cliente, "cp03-login@ejemplo.test")

    assert respuesta.status_code == 403
    assert respuesta.json()["error"]["codigo"] == "CORREO_NO_VERIFICADO"


def test_ingreso_correcto_y_acceso_con_el_token(cliente, crear_usuario):
    usuario_id = crear_usuario("activo@ejemplo.test")

    sesion = _login(cliente, "activo@ejemplo.test")

    assert sesion.status_code == 200
    datos = sesion.json()
    assert datos["rol"] == "candidato"
    yo = cliente.get("/auth/yo", headers={"Authorization": f"Bearer {datos['token_acceso']}"})
    assert yo.status_code == 200
    assert yo.json()["id"] == usuario_id
    with obtener_engine().connect() as conexion:
        recien = conexion.execute(
            text(
                "SELECT fecha_ultima_actividad > now() - interval '1 minute' "
                "FROM candidato WHERE usuario_id = :u"
            ),
            {"u": usuario_id},
        ).scalar_one()
    assert recien


def test_sin_token_o_con_token_falso_no_hay_acceso(cliente):
    assert cliente.get("/auth/yo").status_code == 401
    falso = cliente.get("/auth/yo", headers={"Authorization": "Bearer no.es.un.jwt"})
    assert falso.status_code == 401


def test_renovacion_rotacion_y_cierre(cliente, crear_usuario):
    crear_usuario("renovar@ejemplo.test", rol="reclutador")
    primera = _login(cliente, "renovar@ejemplo.test").json()

    renovada = cliente.post("/auth/renovar", json={"token_renovacion": primera["token_renovacion"]})
    assert renovada.status_code == 200
    nueva = renovada.json()["token_renovacion"]

    reutilizada = cliente.post(
        "/auth/renovar", json={"token_renovacion": primera["token_renovacion"]}
    )
    assert reutilizada.status_code == 401
    # La reutilización revocó también la sesión nueva.
    revocada = cliente.post("/auth/renovar", json={"token_renovacion": nueva})
    assert revocada.status_code == 401

    otra = _login(cliente, "renovar@ejemplo.test").json()
    cierre = cliente.post(
        "/auth/cerrar-sesion", json={"token_renovacion": otra["token_renovacion"]}
    )
    assert cierre.status_code == 204
    despues = cliente.post("/auth/renovar", json={"token_renovacion": otra["token_renovacion"]})
    assert despues.status_code == 401


def test_limite_de_intentos_de_inicio_de_sesion(cliente, crear_usuario):
    crear_usuario("limite@ejemplo.test")
    for _ in range(5):
        assert _login(cliente, "limite@ejemplo.test", "otra-clave").status_code == 401

    bloqueado = _login(cliente, "limite@ejemplo.test")

    assert bloqueado.status_code == 429
    assert bloqueado.json()["error"]["codigo"] == "DEMASIADOS_INTENTOS"
    assert int(bloqueado.headers["Retry-After"]) > 0


def test_limite_de_intentos_de_registro(cliente):
    for numero in range(5):
        cliente.post(
            "/auth/registro",
            json={
                "nombre": "Ana Prueba",
                "correo": f"registro{numero}@ejemplo.test",
                "contrasena": CONTRASENA,
                "acepta_politica": True,
            },
        )

    respuesta = cliente.post(
        "/auth/registro",
        json={
            "nombre": "Ana Prueba",
            "correo": "registro-extra@ejemplo.test",
            "contrasena": CONTRASENA,
            "acepta_politica": True,
        },
    )

    assert respuesta.status_code == 429


def test_cp05_recuperacion_de_contrasena_en_la_api(cliente, crear_usuario):
    enlaces: list[str] = []

    class Correo:
        def enviar_recuperacion(self, nombre, correo, enlace):
            enlaces.append(enlace)

    app.dependency_overrides[obtener_enviador_correo] = Correo
    try:
        crear_usuario("cp05@ejemplo.test")
        existe = cliente.post("/auth/recuperar-contrasena", json={"correo": "cp05@ejemplo.test"})
        no_existe = cliente.post(
            "/auth/recuperar-contrasena", json={"correo": "nadie@ejemplo.test"}
        )
        assert existe.status_code == no_existe.status_code == 202
        assert existe.json() == no_existe.json()

        token = parse_qs(urlparse(enlaces[-1]).query)["token"][0]
        cuerpo = {"token": token, "nueva_contrasena": "clave-nueva-123"}
        assert cliente.post("/auth/restablecer-contrasena", json=cuerpo).status_code == 200
        assert cliente.post("/auth/restablecer-contrasena", json=cuerpo).status_code == 400

        assert _login(cliente, "cp05@ejemplo.test", "clave-nueva-123").status_code == 200
        assert _login(cliente, "cp05@ejemplo.test").status_code == 401
    finally:
        app.dependency_overrides.pop(obtener_enviador_correo, None)
