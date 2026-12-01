"""Pruebas del registro y la verificación de candidatos (T06: CP-01, CP-02 y CP-03).

Usan repositorio, correo y reloj en memoria, y solo datos ficticios.
"""

from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta

import pytest

from app.application.users.registro import DatosRegistro, ServicioRegistro
from app.domain.users.entities import (
    VERSION_POLITICA_DATOS,
    EstadoUsuario,
    NombreRol,
    TipoToken,
    TokenCuenta,
    Usuario,
)
from app.domain.users.errors import (
    CorreoYaRegistrado,
    EnlaceInvalido,
    ErrorServicioCorreo,
    PoliticaNoAceptada,
)
from app.infrastructure.security.contrasenas import HasherArgon2
from app.infrastructure.security.tokens import GeneradorTokensSeguro

AHORA = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)


@dataclass
class _Token:
    usuario_id: int
    tipo: TipoToken
    token_hash: str
    vence: datetime
    usado: bool = False


@dataclass
class RepositorioEnMemoria:
    usuarios: dict[int, Usuario] = field(default_factory=dict)
    hashes: dict[int, str] = field(default_factory=dict)
    autorizaciones: list[tuple[int, str, datetime]] = field(default_factory=list)
    tokens: list[_Token] = field(default_factory=list)
    confirmaciones: int = 0

    def buscar_por_correo(self, correo):
        return next((u for u in self.usuarios.values() if u.correo == correo), None)

    def crear_candidato(self, nombre, correo, contrasena_hash, version_politica):
        if self.buscar_por_correo(correo):
            raise CorreoYaRegistrado()
        usuario = Usuario(
            id=len(self.usuarios) + 1,
            nombre=nombre,
            correo=correo,
            rol=NombreRol.CANDIDATO,
            estado=EstadoUsuario.PENDIENTE_VERIFICACION,
            correo_verificado=False,
        )
        self.usuarios[usuario.id] = usuario
        self.hashes[usuario.id] = contrasena_hash
        self.autorizaciones.append((usuario.id, version_politica, AHORA))
        return usuario

    def activar(self, usuario_id):
        usuario = self.usuarios[usuario_id]
        usuario.estado = EstadoUsuario.ACTIVO
        usuario.correo_verificado = True

    def guardar_token(self, usuario_id, tipo, token_hash, vence):
        self.tokens.append(_Token(usuario_id, tipo, token_hash, vence))

    def buscar_token(self, token_hash, tipo):
        for indice, t in enumerate(self.tokens):
            if t.token_hash == token_hash and t.tipo == tipo:
                return TokenCuenta(indice, t.usuario_id, t.tipo, t.vence, t.usado)
        return None

    def marcar_token_usado(self, token_id):
        if self.tokens[token_id].usado:
            return False
        self.tokens[token_id].usado = True
        return True

    def invalidar_tokens(self, usuario_id, tipo):
        for t in self.tokens:
            if t.usuario_id == usuario_id and t.tipo == tipo:
                t.usado = True

    def confirmar(self):
        self.confirmaciones += 1


@dataclass
class CorreoEnMemoria:
    enviados: list[tuple[str, str, str]] = field(default_factory=list)
    falla: bool = False

    def enviar_verificacion(self, nombre, correo, enlace):
        if self.falla:
            raise ErrorServicioCorreo()
        self.enviados.append((nombre, correo, enlace))

    @property
    def ultimo_token(self) -> str:
        return self.enviados[-1][2].split("token=")[1]


@dataclass
class RelojFijo:
    momento: datetime = AHORA

    def ahora(self):
        return self.momento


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
