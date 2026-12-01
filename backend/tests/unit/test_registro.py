"""Pruebas del registro y la verificación de candidatos (T06: CP-01, CP-02 y CP-03).

Usan repositorio, correo y reloj en memoria, y solo datos ficticios.
"""

from datetime import timedelta

import pytest

from app.application.users.registro import DatosRegistro, ServicioRegistro
from app.domain.users.entities import VERSION_POLITICA_DATOS, EstadoUsuario, NombreRol
from app.domain.users.errors import CorreoYaRegistrado, EnlaceInvalido, PoliticaNoAceptada
from app.infrastructure.security.contrasenas import HasherArgon2
from app.infrastructure.security.tokens import GeneradorTokensSeguro
from tests.dobles import AHORA, CorreoEnMemoria, RelojFijo, RepositorioEnMemoria


@pytest.fixture
def repo():
    return RepositorioEnMemoria()


@pytest.fixture
def correo():
    return CorreoEnMemoria()


@pytest.fixture
def reloj():
    return RelojFijo()


@pytest.fixture
def servicio(repo, correo, reloj):
    return ServicioRegistro(
        repositorio=repo,
        hasher=HasherArgon2(),
        tokens=GeneradorTokensSeguro(),
        correo=correo,
        reloj=reloj,
        construir_enlace=lambda token: f"https://app.ejemplo.test/verificar-correo?token={token}",
    )


def _datos(**cambios) -> DatosRegistro:
    base = {
        "nombre": "Ana Prueba",
        "correo": "Ana.Prueba@Ejemplo.test ",
        "contrasena": "clave-segura-123",
        "acepta_politica": True,
    }
    return DatosRegistro(**(base | cambios))


# --- CP-01: registro válido ---
def test_cp01_registro_valido_deja_la_cuenta_pendiente_y_envia_el_correo(servicio, repo, correo):
    resultado = servicio.registrar(_datos())

    usuario = repo.usuarios[resultado.usuario_id]
    assert usuario.estado == EstadoUsuario.PENDIENTE_VERIFICACION
    assert usuario.rol == NombreRol.CANDIDATO
    assert usuario.correo == "ana.prueba@ejemplo.test"
    assert resultado.correo_enviado
    assert correo.enviados[0][:2] == ("Ana Prueba", "ana.prueba@ejemplo.test")
    assert repo.confirmaciones == 1


def test_cp01_registra_la_autorizacion_con_la_version_de_la_politica(servicio, repo):
    resultado = servicio.registrar(_datos())

    assert repo.autorizaciones == [(resultado.usuario_id, VERSION_POLITICA_DATOS, AHORA)]


def test_la_contrasena_se_guarda_con_argon2(servicio, repo):
    resultado = servicio.registrar(_datos())

    contrasena_hash = repo.hashes[resultado.usuario_id]
    assert contrasena_hash.startswith("$argon2")
    assert HasherArgon2().verificar(contrasena_hash, "clave-segura-123")


def test_el_token_se_guarda_solo_como_hash(servicio, repo, correo):
    servicio.registrar(_datos())

    token = correo.ultimo_token
    assert repo.tokens[0].token_hash != token
    assert repo.tokens[0].token_hash == GeneradorTokensSeguro().hashear(token)
    assert repo.tokens[0].vence == AHORA + timedelta(hours=24)


# --- CP-02: sin aceptar la política ---
def test_cp02_sin_aceptar_la_politica_no_se_crea_la_cuenta(servicio, repo, correo):
    with pytest.raises(PoliticaNoAceptada):
        servicio.registrar(_datos(acepta_politica=False))

    assert repo.usuarios == {}
    assert repo.autorizaciones == []
    assert correo.enviados == []


def test_correo_ya_registrado(servicio):
    servicio.registrar(_datos())

    with pytest.raises(CorreoYaRegistrado):
        servicio.registrar(_datos(correo="ana.prueba@ejemplo.test"))


def test_si_falla_el_correo_la_cuenta_queda_creada_y_se_informa(servicio, repo, correo):
    correo.falla = True

    resultado = servicio.registrar(_datos())

    assert not resultado.correo_enviado
    assert resultado.usuario_id in repo.usuarios


# --- RF-02 y CP-03: verificación ---
def test_cp03_una_cuenta_sin_verificar_no_puede_ingresar(servicio, repo):
    resultado = servicio.registrar(_datos())

    assert not repo.usuarios[resultado.usuario_id].puede_ingresar()


def test_el_enlace_valido_activa_la_cuenta(servicio, repo, correo):
    resultado = servicio.registrar(_datos())

    servicio.verificar(correo.ultimo_token)

    usuario = repo.usuarios[resultado.usuario_id]
    assert usuario.estado == EstadoUsuario.ACTIVO
    assert usuario.puede_ingresar()


def test_el_enlace_es_de_un_solo_uso(servicio, correo):
    servicio.registrar(_datos())
    token = correo.ultimo_token
    servicio.verificar(token)

    with pytest.raises(EnlaceInvalido):
        servicio.verificar(token)


def test_el_enlace_vencido_no_activa_la_cuenta(servicio, repo, correo, reloj):
    resultado = servicio.registrar(_datos())
    reloj.momento = AHORA + timedelta(hours=24, seconds=1)

    with pytest.raises(EnlaceInvalido):
        servicio.verificar(correo.ultimo_token)
    assert not repo.usuarios[resultado.usuario_id].puede_ingresar()


def test_un_enlace_inexistente_es_invalido(servicio):
    with pytest.raises(EnlaceInvalido):
        servicio.verificar("token-que-no-existe")


# --- Reenvío ---
def test_el_reenvio_invalida_el_enlace_anterior(servicio, correo):
    servicio.registrar(_datos())
    anterior = correo.ultimo_token

    servicio.reenviar("ana.prueba@ejemplo.test")

    assert len(correo.enviados) == 2
    with pytest.raises(EnlaceInvalido):
        servicio.verificar(anterior)
    servicio.verificar(correo.ultimo_token)


def test_el_reenvio_no_revela_si_la_cuenta_existe(servicio, correo):
    servicio.reenviar("nadie@ejemplo.test")

    assert correo.enviados == []


def test_no_se_reenvia_a_una_cuenta_ya_verificada(servicio, correo):
    servicio.registrar(_datos())
    servicio.verificar(correo.ultimo_token)

    servicio.reenviar("ana.prueba@ejemplo.test")

    assert len(correo.enviados) == 1
