"""Pruebas de la administración de usuarios internos y cuentas (T09: RF-05)."""

from datetime import timedelta

import pytest

from app.application.users.administracion import CambiosUsuario, ServicioAdministracionUsuarios
from app.domain.users.entities import EstadoUsuario, NombreRol, TipoToken
from app.domain.users.errors import (
    CorreoYaRegistrado,
    OperacionNoPermitida,
    UsuarioNoEncontrado,
)
from app.infrastructure.security.contrasenas import HasherArgon2
from tests.dobles import AHORA, RepositorioEnMemoria


@pytest.fixture
def repo():
    return RepositorioEnMemoria()


@pytest.fixture
def servicio(repo):
    return ServicioAdministracionUsuarios(repo, HasherArgon2())


@pytest.fixture
def admin(repo):
    return repo.crear_usuario(
        "Admin", "admin@ejemplo.test", "x", NombreRol.ADMINISTRADOR, EstadoUsuario.ACTIVO, True
    )


@pytest.fixture
def candidato(repo):
    return repo.crear_usuario(
        "Candidato", "cand@ejemplo.test", "x", NombreRol.CANDIDATO, EstadoUsuario.ACTIVO, True
    )


def test_crea_un_reclutador_activo_con_su_rol(servicio, repo, admin):
    reclutador = servicio.crear_interno(
        admin, "Rita Reclutadora", "RITA@ejemplo.test", "clave-segura-123", NombreRol.RECLUTADOR
    )

    assert reclutador.rol == NombreRol.RECLUTADOR
    assert reclutador.correo == "rita@ejemplo.test"
    assert reclutador.puede_ingresar()
    assert HasherArgon2().verificar(repo.hashes[reclutador.id], "clave-segura-123")


def test_no_crea_cuentas_de_candidato(servicio, admin):
    with pytest.raises(OperacionNoPermitida) as error:
        servicio.crear_interno(admin, "X", "x@ejemplo.test", "clave-123456", NombreRol.CANDIDATO)

    assert error.value.codigo == "ROL_NO_PERMITIDO"


def test_correo_repetido(servicio, admin):
    with pytest.raises(CorreoYaRegistrado):
        servicio.crear_interno(
            admin, "Otro", "admin@ejemplo.test", "clave-123456", NombreRol.RECLUTADOR
        )


def test_modifica_un_usuario_interno_y_su_rol(servicio, repo, admin):
    reclutador = servicio.crear_interno(
        admin, "Rita", "rita@ejemplo.test", "clave-123456", NombreRol.RECLUTADOR
    )

    modificado = servicio.modificar(
        admin, reclutador.id, CambiosUsuario(nombre="Rita López", rol=NombreRol.ADMINISTRADOR)
    )

    assert modificado.nombre == "Rita López"
    assert modificado.rol == NombreRol.ADMINISTRADOR


def test_cambiar_la_contrasena_cierra_sus_sesiones(servicio, repo, admin):
    reclutador = servicio.crear_interno(
        admin, "Rita", "rita@ejemplo.test", "clave-123456", NombreRol.RECLUTADOR
    )
    repo.guardar_token(reclutador.id, TipoToken.RENOVACION_SESION, "h", AHORA + timedelta(days=1))

    servicio.modificar(admin, reclutador.id, CambiosUsuario(contrasena="clave-nueva-789"))

    assert repo.buscar_token("h", TipoToken.RENOVACION_SESION).usado


def test_no_modifica_los_datos_de_un_candidato(servicio, admin, candidato):
    with pytest.raises(OperacionNoPermitida):
        servicio.modificar(admin, candidato.id, CambiosUsuario(nombre="Otro"))


def test_el_administrador_no_se_quita_su_propio_rol(servicio, admin):
    with pytest.raises(OperacionNoPermitida):
        servicio.modificar(admin, admin.id, CambiosUsuario(rol=NombreRol.RECLUTADOR))


def test_desactiva_un_candidato_y_cierra_sus_sesiones(servicio, repo, admin, candidato):
    repo.guardar_token(candidato.id, TipoToken.RENOVACION_SESION, "h", AHORA + timedelta(days=1))

    desactivado = servicio.desactivar(admin, candidato.id)

    assert desactivado.estado == EstadoUsuario.INACTIVO
    assert not desactivado.puede_ingresar()
    assert repo.buscar_token("h", TipoToken.RENOVACION_SESION).usado


def test_el_administrador_no_se_desactiva_a_si_mismo(servicio, admin):
    with pytest.raises(OperacionNoPermitida):
        servicio.desactivar(admin, admin.id)


def test_reactivar_devuelve_el_estado_segun_la_verificacion(servicio, repo, admin):
    pendiente = repo.crear_usuario(
        "P", "p@ejemplo.test", "x", NombreRol.CANDIDATO, EstadoUsuario.INACTIVO, False
    )

    assert servicio.reactivar(admin, pendiente.id).estado == EstadoUsuario.PENDIENTE_VERIFICACION


def test_usuario_inexistente(servicio, admin):
    with pytest.raises(UsuarioNoEncontrado):
        servicio.desactivar(admin, 999)


def test_listar_filtra_por_rol_y_estado(servicio, admin, candidato):
    assert servicio.listar(rol=NombreRol.CANDIDATO) == [candidato]
    assert servicio.listar(estado=EstadoUsuario.INACTIVO) == []


def test_elimina_una_cuenta_pendiente_de_verificacion(servicio, repo, admin):
    pendiente = repo.crear_usuario(
        "Pendiente",
        "pend@ejemplo.test",
        "x",
        NombreRol.CANDIDATO,
        EstadoUsuario.PENDIENTE_VERIFICACION,
        False,
    )

    servicio.eliminar(admin, pendiente.id)

    assert repo.buscar_por_id(pendiente.id) is None
    assert repo.confirmaciones == 1


def test_no_elimina_su_propia_cuenta(servicio, admin):
    with pytest.raises(OperacionNoPermitida) as error:
        servicio.eliminar(admin, admin.id)

    assert error.value.codigo == "AUTOELIMINACION_NO_PERMITIDA"


def test_no_elimina_un_reclutador_con_vacantes(servicio, repo, admin):
    reclutador = repo.crear_usuario(
        "Rita", "rita@ejemplo.test", "x", NombreRol.RECLUTADOR, EstadoUsuario.ACTIVO, True
    )
    repo.con_vacantes.add(reclutador.id)

    with pytest.raises(OperacionNoPermitida) as error:
        servicio.eliminar(admin, reclutador.id)

    assert error.value.codigo == "USUARIO_CON_VACANTES"
    assert repo.buscar_por_id(reclutador.id) is not None


def test_eliminar_una_cuenta_inexistente(servicio, admin):
    with pytest.raises(UsuarioNoEncontrado):
        servicio.eliminar(admin, 999)
