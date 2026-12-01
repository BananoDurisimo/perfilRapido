"""Administración de usuarios contra PostgreSQL (T09).

Criterio de finalización: un administrador crea un reclutador que puede iniciar
sesión con su rol, y solo el administrador accede a estos endpoints.
"""

from uuid import uuid4

import pytest

from app.interfaces.cli.crear_administrador import main as crear_administrador
from tests.integration.conftest import CONTRASENA, requiere_base

pytestmark = requiere_base


@pytest.fixture
def admin(crear_cuenta, autenticar):
    # Correo único por prueba: la base se conserva entre las pruebas del módulo.
    correo = f"admin-{uuid4().hex[:8]}@ejemplo.test"
    crear_cuenta(correo, rol="administrador")
    return autenticar(correo)


def test_el_administrador_crea_un_reclutador_que_ingresa_con_su_rol(cliente, admin):
    creado = cliente.post(
        "/admin/usuarios",
        headers=admin,
        json={
            "nombre": "Rita Reclutadora",
            "correo": "rita@ejemplo.test",
            "contrasena": "clave-rita-123",
            "rol": "reclutador",
        },
    )
    assert creado.status_code == 201
    assert creado.json()["estado"] == "activo"

    sesion = cliente.post(
        "/auth/login", json={"correo": "rita@ejemplo.test", "contrasena": "clave-rita-123"}
    )
    assert sesion.status_code == 200
    assert sesion.json()["rol"] == "reclutador"


@pytest.mark.parametrize("rol", ["reclutador", "candidato"])
def test_solo_el_administrador_accede(cliente, crear_cuenta, autenticar, rol):
    crear_cuenta(f"{rol}-acceso@ejemplo.test", rol=rol)
    cabecera = autenticar(f"{rol}-acceso@ejemplo.test")

    assert cliente.get("/admin/usuarios", headers=cabecera).status_code == 403
    assert cliente.get("/admin/usuarios").status_code == 401


def test_desactivar_un_candidato_le_impide_ingresar(cliente, admin, crear_cuenta):
    candidato_id = crear_cuenta("desactivar@ejemplo.test")

    respuesta = cliente.post(f"/admin/usuarios/{candidato_id}/desactivar", headers=admin)

    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "inactivo"
    sesion = cliente.post(
        "/auth/login", json={"correo": "desactivar@ejemplo.test", "contrasena": CONTRASENA}
    )
    assert sesion.status_code == 403
    assert sesion.json()["error"]["codigo"] == "CUENTA_INACTIVA"


def test_listar_y_modificar(cliente, admin, crear_cuenta):
    reclutador_id = crear_cuenta("modificar@ejemplo.test", rol="reclutador")

    modificado = cliente.patch(
        f"/admin/usuarios/{reclutador_id}", headers=admin, json={"nombre": "Nombre Nuevo"}
    )
    assert modificado.status_code == 200
    assert modificado.json()["nombre"] == "Nombre Nuevo"

    reclutadores = cliente.get("/admin/usuarios?rol=reclutador", headers=admin).json()
    assert {u["correo"] for u in reclutadores} >= {"modificar@ejemplo.test"}


def test_el_comando_crea_el_primer_administrador(cliente, base_migrada, monkeypatch):
    monkeypatch.setenv("ADMIN_CONTRASENA", "clave-admin-inicial")

    crear_administrador(["--nombre", "Primer Admin", "--correo", "primero@ejemplo.test"])

    sesion = cliente.post(
        "/auth/login",
        json={"correo": "primero@ejemplo.test", "contrasena": "clave-admin-inicial"},
    )
    assert sesion.status_code == 200
    assert sesion.json()["rol"] == "administrador"


def test_preparar_despliegue_crea_el_administrador_una_sola_vez(cliente, base_migrada, monkeypatch):
    from app.interfaces.cli.preparar_despliegue import crear_administrador_inicial

    monkeypatch.setenv("ADMIN_CORREO", "despliegue@ejemplo.test")
    monkeypatch.setenv("ADMIN_CONTRASENA", "clave-despliegue-123")

    assert crear_administrador_inicial() == "Administrador inicial creado."
    assert crear_administrador_inicial() == "El administrador inicial ya existe."
    sesion = cliente.post(
        "/auth/login",
        json={"correo": "despliegue@ejemplo.test", "contrasena": "clave-despliegue-123"},
    )
    assert sesion.json()["rol"] == "administrador"
