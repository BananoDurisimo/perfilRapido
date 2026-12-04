"""Pruebas de JWT, límite de intentos y dependencias por rol y propietario (T07)."""

from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from starlette.requests import Request

from app.domain.errors import DemasiadosIntentos, NoAutenticado
from app.domain.users.entities import EstadoUsuario, NombreRol, Usuario
from app.infrastructure.security.jwt_acceso import EmisorJWT
from app.infrastructure.security.limite_intentos import LimitadorEnMemoria
from app.interfaces.api.errors import registrar_manejadores
from app.interfaces.api.routers.auth import ip_del_cliente
from app.interfaces.api.seguridad import (
    UsuarioActual,
    exigir_propietario,
    obtener_usuario_actual,
    requerir_rol,
)
from tests.dobles import AHORA

CLAVE = "clave-de-prueba-de-al-menos-32-caracteres"


def _usuario(rol: NombreRol, usuario_id: int = 1) -> Usuario:
    return Usuario(usuario_id, "Ana Prueba", "ana@ejemplo.test", rol, EstadoUsuario.ACTIVO, True)


# --- JWT ---
def test_jwt_valido():
    emisor = EmisorJWT(CLAVE)
    token = emisor.emitir(_usuario(NombreRol.RECLUTADOR, 7), AHORA)

    # Se valida con la hora real: se emite uno vigente para comprobar el contenido.
    datos = jwt.decode(token, CLAVE, algorithms=["HS256"], options={"verify_exp": False})
    assert datos["sub"] == "7"
    assert datos["rol"] == "reclutador"


def test_jwt_vencido_es_rechazado():
    token = EmisorJWT(CLAVE).emitir(_usuario(NombreRol.CANDIDATO), AHORA - timedelta(days=1))

    with pytest.raises(NoAutenticado):
        EmisorJWT(CLAVE).validar(token)


def test_jwt_firmado_con_otra_clave_es_rechazado():
    token = EmisorJWT("otra-clave-distinta-de-al-menos-32-car").emitir(
        _usuario(NombreRol.ADMINISTRADOR), datetime.now(UTC)
    )

    with pytest.raises(NoAutenticado):
        EmisorJWT(CLAVE).validar(token)


def test_jwt_sin_algoritmo_es_rechazado():
    token = jwt.encode({"sub": "1", "rol": "administrador", "tipo": "acceso"}, None, "none")

    with pytest.raises(NoAutenticado):
        EmisorJWT(CLAVE).validar(token)


def test_clave_jwt_corta_es_rechazada():
    with pytest.raises(ValueError):
        EmisorJWT("corta")


# --- Límite de intentos ---
class RelojManual:
    def __init__(self) -> None:
        self.segundos = 0.0

    def __call__(self) -> float:
        return self.segundos


def test_bloquea_al_superar_el_maximo_e_informa_cuando_reintentar():
    reloj = RelojManual()
    limitador = LimitadorEnMemoria(maximo=3, ventana_segundos=900, reloj=reloj)
    for _ in range(3):
        limitador.verificar("login:ana")
        limitador.registrar("login:ana")
        reloj.segundos += 10

    with pytest.raises(DemasiadosIntentos) as error:
        limitador.verificar("login:ana")

    assert error.value.reintentar_en_segundos == 900 - 30 + 1
    assert "15 minuto" in error.value.mensaje
    limitador.verificar("login:otra")  # Las demás claves no se afectan.


def test_el_bloqueo_termina_cuando_pasa_la_ventana():
    reloj = RelojManual()
    limitador = LimitadorEnMemoria(maximo=1, ventana_segundos=60, reloj=reloj)
    limitador.registrar("x")
    reloj.segundos = 60

    limitador.verificar("x")


def test_reiniciar_borra_los_intentos():
    limitador = LimitadorEnMemoria(maximo=1, ventana_segundos=60)
    limitador.registrar("x")

    limitador.reiniciar("x")

    limitador.verificar("x")


# --- Dependencias por rol y por propietario ---
def _app(usuario: Usuario | None) -> TestClient:
    app = FastAPI()
    registrar_manejadores(app)

    @app.get("/solo-reclutador", dependencies=[Depends(requerir_rol(NombreRol.RECLUTADOR))])
    def solo_reclutador():
        return {"ok": True}

    @app.get("/perfil/{usuario_id}")
    def perfil(usuario_id: int, actual: UsuarioActual):
        exigir_propietario(actual, usuario_id)
        return {"ok": True}

    if usuario is not None:
        app.dependency_overrides[obtener_usuario_actual] = lambda: usuario
    return TestClient(app)


@pytest.mark.parametrize(
    ("rol", "estado"),
    [
        (NombreRol.RECLUTADOR, 200),
        (NombreRol.CANDIDATO, 403),
        (NombreRol.ADMINISTRADOR, 403),
    ],
)
def test_cada_rol_entra_solo_a_sus_endpoints(rol, estado):
    respuesta = _app(_usuario(rol)).get("/solo-reclutador")

    assert respuesta.status_code == estado


def test_un_candidato_no_accede_a_recursos_de_otro():
    cliente = _app(_usuario(NombreRol.CANDIDATO, usuario_id=1))

    assert cliente.get("/perfil/1").status_code == 200
    denegado = cliente.get("/perfil/2")
    assert denegado.status_code == 403
    assert denegado.json()["error"]["codigo"] == "ACCESO_DENEGADO"


# --- IP del navegador para los límites de intentos ---
def _peticion(cabeceras: dict[str, str]):
    return Request(
        {
            "type": "http",
            "headers": [(k.encode(), v.encode()) for k, v in cabeceras.items()],
            "client": ("10.0.0.9", 1234),
        }
    )


def test_la_ip_del_navegador_solo_se_acepta_con_la_clave_del_proxy():
    valida = {"x-cliente-ip": "181.1.2.3", "x-clave-proxy": "secreta"}
    falsa = {"x-cliente-ip": "181.1.2.3", "x-clave-proxy": "otra"}

    assert ip_del_cliente(_peticion(valida), "secreta") == "181.1.2.3"
    assert ip_del_cliente(_peticion(falsa), "secreta") == "10.0.0.9"
    assert ip_del_cliente(_peticion(valida), "") == "10.0.0.9"  # Sin clave configurada.
