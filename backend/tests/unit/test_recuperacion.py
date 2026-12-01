"""Pruebas de la recuperación de contraseña (T08: CP-05)."""

from datetime import timedelta

import pytest

from app.application.users.recuperacion import ServicioRecuperacion
from app.domain.users.entities import EstadoUsuario, NombreRol, TipoToken
from app.domain.users.errors import EnlaceInvalido
from app.infrastructure.security.contrasenas import HasherArgon2
from app.infrastructure.security.tokens import GeneradorTokensSeguro
from tests.dobles import AHORA, CorreoEnMemoria, RelojFijo, RepositorioEnMemoria


@pytest.fixture
def repo():
    repo = RepositorioEnMemoria()
    repo.crear_usuario(
        "Ana Prueba",
        "ana@ejemplo.test",
        HasherArgon2().hashear("clave-anterior-1"),
        NombreRol.CANDIDATO,
        EstadoUsuario.ACTIVO,
        True,
    )
    return repo


@pytest.fixture
def correo():
    return CorreoEnMemoria()


@pytest.fixture
def reloj():
    return RelojFijo()


@pytest.fixture
def servicio(repo, correo, reloj):
    return ServicioRecuperacion(
        repositorio=repo,
        hasher=HasherArgon2(),
        tokens=GeneradorTokensSeguro(),
        correo=correo,
        reloj=reloj,
        construir_enlace=lambda t: f"https://app.ejemplo.test/restablecer-contrasena?token={t}",
    )


def test_cp05_restablecer_con_enlace_valido_actualiza_la_contrasena(servicio, repo, correo):
    servicio.solicitar("ANA@ejemplo.test")

    servicio.restablecer(correo.ultimo_token, "clave-nueva-123")

    assert HasherArgon2().verificar(repo.hashes[1], "clave-nueva-123")
    assert not HasherArgon2().verificar(repo.hashes[1], "clave-anterior-1")


def test_el_enlace_no_se_puede_reutilizar(servicio, correo):
    servicio.solicitar("ana@ejemplo.test")
    token = correo.ultimo_token
    servicio.restablecer(token, "clave-nueva-123")

    with pytest.raises(EnlaceInvalido):
        servicio.restablecer(token, "otra-clave-456")


def test_el_enlace_vence_en_una_hora(servicio, correo, reloj):
    servicio.solicitar("ana@ejemplo.test")
    reloj.momento = AHORA + timedelta(hours=1)

    with pytest.raises(EnlaceInvalido):
        servicio.restablecer(correo.ultimo_token, "clave-nueva-123")


def test_una_nueva_solicitud_invalida_el_enlace_anterior(servicio, correo):
    servicio.solicitar("ana@ejemplo.test")
    anterior = correo.ultimo_token
    servicio.solicitar("ana@ejemplo.test")

    with pytest.raises(EnlaceInvalido):
        servicio.restablecer(anterior, "clave-nueva-123")


def test_restablecer_cierra_las_sesiones_abiertas(servicio, repo, correo):
    repo.guardar_token(1, TipoToken.RENOVACION_SESION, "hash-sesion", AHORA + timedelta(days=7))
    servicio.solicitar("ana@ejemplo.test")

    servicio.restablecer(correo.ultimo_token, "clave-nueva-123")

    sesion = repo.buscar_token("hash-sesion", TipoToken.RENOVACION_SESION)
    assert sesion.usado


def test_no_revela_si_el_correo_existe(servicio, correo):
    servicio.solicitar("nadie@ejemplo.test")

    assert correo.enviados == []


def test_si_falla_el_correo_no_se_revela_el_error(servicio, correo):
    correo.falla = True

    servicio.solicitar("ana@ejemplo.test")  # No lanza.


def test_una_cuenta_desactivada_no_recibe_enlace(servicio, repo, correo):
    repo.usuarios[1].estado = EstadoUsuario.INACTIVO

    servicio.solicitar("ana@ejemplo.test")

    assert correo.enviados == []


def test_un_token_de_verificacion_no_sirve_para_restablecer(servicio, repo):
    token = "token-de-verificacion"
    repo.guardar_token(
        1,
        TipoToken.VERIFICACION_CORREO,
        GeneradorTokensSeguro().hashear(token),
        AHORA + timedelta(hours=1),
    )

    with pytest.raises(EnlaceInvalido):
        servicio.restablecer(token, "clave-nueva-123")
