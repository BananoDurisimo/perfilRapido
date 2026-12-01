"""Pruebas del inicio de sesión, la renovación y el cierre (T07: CP-04 y CP-03)."""

from datetime import timedelta

import jwt
import pytest

from app.application.users.sesion import ServicioSesion
from app.domain.users.entities import EstadoUsuario, NombreRol
from app.domain.users.errors import (
    CorreoNoVerificado,
    CredencialesInvalidas,
    CuentaInactiva,
    SesionInvalida,
)
from app.infrastructure.security.contrasenas import HasherArgon2
from app.infrastructure.security.jwt_acceso import EmisorJWT
from app.infrastructure.security.tokens import GeneradorTokensSeguro
from tests.dobles import AHORA, RelojFijo, RepositorioEnMemoria

CLAVE = "clave-de-prueba-de-al-menos-32-caracteres"
CONTRASENA = "clave-segura-123"


@pytest.fixture(scope="module")
def hash_contrasena():
    return HasherArgon2().hashear(CONTRASENA)


@pytest.fixture
def repo():
    return RepositorioEnMemoria()


@pytest.fixture
def reloj():
    return RelojFijo()


@pytest.fixture
def servicio(repo, reloj):
    return ServicioSesion(
        repositorio=repo,
        hasher=HasherArgon2(),
        tokens=GeneradorTokensSeguro(),
        emisor=EmisorJWT(CLAVE),
        reloj=reloj,
    )


@pytest.fixture
def crear(repo, hash_contrasena):
    def _crear(
        correo="ana@ejemplo.test",
        rol=NombreRol.CANDIDATO,
        estado=EstadoUsuario.ACTIVO,
        verificado=True,
    ):
        return repo.crear_usuario("Ana Prueba", correo, hash_contrasena, rol, estado, verificado)

    return _crear


# --- CP-04: contraseña incorrecta ---
def test_cp04_contrasena_incorrecta_niega_el_acceso(servicio, crear):
    crear()

    with pytest.raises(CredencialesInvalidas):
        servicio.iniciar_sesion("ana@ejemplo.test", "otra-clave")


def test_correo_inexistente_da_el_mismo_error(servicio):
    with pytest.raises(CredencialesInvalidas) as error:
        servicio.iniciar_sesion("nadie@ejemplo.test", CONTRASENA)

    assert error.value.codigo == "CREDENCIALES_INVALIDAS"


# --- CP-03: correo sin verificar ---
def test_cp03_candidato_sin_verificar_no_ingresa(servicio, crear):
    crear(estado=EstadoUsuario.PENDIENTE_VERIFICACION, verificado=False)

    with pytest.raises(CorreoNoVerificado):
        servicio.iniciar_sesion("ana@ejemplo.test", CONTRASENA)


def test_sin_verificar_y_con_contrasena_incorrecta_no_revela_el_estado(servicio, crear):
    crear(estado=EstadoUsuario.PENDIENTE_VERIFICACION, verificado=False)

    with pytest.raises(CredencialesInvalidas):
        servicio.iniciar_sesion("ana@ejemplo.test", "otra-clave")


def test_cuenta_inactiva_no_ingresa(servicio, crear):
    crear(estado=EstadoUsuario.INACTIVO)

    with pytest.raises(CuentaInactiva):
        servicio.iniciar_sesion("ana@ejemplo.test", CONTRASENA)


# --- Ingreso correcto ---
@pytest.mark.parametrize("rol", list(NombreRol))
def test_cada_rol_recibe_un_token_con_su_rol(servicio, crear, rol):
    usuario = crear(rol=rol)

    _, par = servicio.iniciar_sesion(" ANA@ejemplo.test", CONTRASENA)

    datos = jwt.decode(par.acceso, CLAVE, algorithms=["HS256"], options={"verify_exp": False})
    assert datos["sub"] == str(usuario.id)
    assert datos["rol"] == rol.value
    assert datos["exp"] - datos["iat"] == 15 * 60
    assert par.acceso_expira_en == 15 * 60


def test_el_ingreso_del_candidato_actualiza_su_actividad(servicio, crear, repo):
    usuario = crear()

    servicio.iniciar_sesion("ana@ejemplo.test", CONTRASENA)

    assert repo.actividad[usuario.id] == AHORA


def test_el_ingreso_de_un_reclutador_no_toca_la_actividad_de_candidatos(servicio, crear, repo):
    crear(rol=NombreRol.RECLUTADOR)

    servicio.iniciar_sesion("ana@ejemplo.test", CONTRASENA)

    assert repo.actividad == {}


def test_el_token_de_renovacion_se_guarda_como_hash_y_vence_en_7_dias(servicio, crear, repo):
    crear()

    _, par = servicio.iniciar_sesion("ana@ejemplo.test", CONTRASENA)

    guardado = repo.tokens[-1]
    assert guardado.token_hash == GeneradorTokensSeguro().hashear(par.renovacion)
    assert guardado.vence == AHORA + timedelta(days=7)


# --- Renovación y revocación ---
def test_renovar_rota_el_token(servicio, crear):
    crear()
    _, par = servicio.iniciar_sesion("ana@ejemplo.test", CONTRASENA)

    _, nuevo = servicio.renovar(par.renovacion)

    assert nuevo.renovacion != par.renovacion
    servicio.renovar(nuevo.renovacion)


def test_reutilizar_un_token_rotado_revoca_todas_las_sesiones(servicio, crear):
    crear()
    _, par = servicio.iniciar_sesion("ana@ejemplo.test", CONTRASENA)
    _, nuevo = servicio.renovar(par.renovacion)

    with pytest.raises(SesionInvalida):
        servicio.renovar(par.renovacion)
    # El token legítimo más reciente también quedó revocado.
    with pytest.raises(SesionInvalida):
        servicio.renovar(nuevo.renovacion)


def test_token_de_renovacion_vencido(servicio, crear, reloj):
    crear()
    _, par = servicio.iniciar_sesion("ana@ejemplo.test", CONTRASENA)
    reloj.momento = AHORA + timedelta(days=7)

    with pytest.raises(SesionInvalida):
        servicio.renovar(par.renovacion)


def test_cerrar_sesion_revoca_el_token(servicio, crear):
    crear()
    _, par = servicio.iniciar_sesion("ana@ejemplo.test", CONTRASENA)

    servicio.cerrar_sesion(par.renovacion)

    with pytest.raises(SesionInvalida):
        servicio.renovar(par.renovacion)


def test_una_cuenta_desactivada_no_renueva(servicio, crear, repo):
    usuario = crear()
    _, par = servicio.iniciar_sesion("ana@ejemplo.test", CONTRASENA)
    repo.usuarios[usuario.id].estado = EstadoUsuario.INACTIVO

    with pytest.raises(SesionInvalida):
        servicio.renovar(par.renovacion)
