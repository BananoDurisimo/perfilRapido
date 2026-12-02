"""Administración de usuarios contra PostgreSQL (T09).

Criterio de finalización: un administrador crea un reclutador que puede iniciar
sesión con su rol, y solo el administrador accede a estos endpoints.
"""

from uuid import uuid4

import pytest
from sqlalchemy import text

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


def test_preparar_despliegue_sincroniza_la_contrasena_del_administrador(
    cliente, base_migrada, monkeypatch
):
    """Si ADMIN_CONTRASENA cambia en Render, el siguiente despliegue recupera el acceso."""
    from app.interfaces.cli.preparar_despliegue import crear_administrador_inicial

    correo = f"sincronizado-{uuid4().hex[:8]}@ejemplo.test"
    monkeypatch.setenv("ADMIN_CORREO", correo)
    monkeypatch.setenv("ADMIN_CONTRASENA", "clave-original-123")
    assert crear_administrador_inicial() == "Administrador inicial creado."

    monkeypatch.setenv("ADMIN_CONTRASENA", "clave-nueva-456")
    assert crear_administrador_inicial() == (
        "Administrador inicial: contraseña actualizada desde ADMIN_CONTRASENA."
    )
    assert crear_administrador_inicial() == "El administrador inicial ya existe."

    anterior = cliente.post(
        "/auth/login",
        json={"correo": correo, "contrasena": "clave-original-123"},
    )
    assert anterior.status_code == 401
    nueva = cliente.post(
        "/auth/login",
        json={"correo": correo, "contrasena": "clave-nueva-456"},
    )
    assert nueva.json()["rol"] == "administrador"


def test_preparar_despliegue_no_toca_cuentas_que_no_son_de_administrador(
    cliente, base_migrada, monkeypatch
):
    from app.domain.users.entities import NombreRol
    from app.infrastructure.database.repositorio_usuarios import RepositorioUsuariosSQL
    from app.infrastructure.database.session import obtener_sesion
    from app.infrastructure.security.contrasenas import HasherArgon2
    from app.interfaces.cli.preparar_despliegue import crear_administrador_inicial

    correo = f"rita-despliegue-{uuid4().hex[:8]}@ejemplo.test"
    sesiones = obtener_sesion()
    sesion = next(sesiones)
    repo = RepositorioUsuariosSQL(sesion)
    repo.crear_interno(
        "Rita",
        correo,
        HasherArgon2().hashear("clave-rita-123"),
        NombreRol.RECLUTADOR,
    )
    repo.confirmar()
    sesiones.close()

    monkeypatch.setenv("ADMIN_CORREO", correo)
    monkeypatch.setenv("ADMIN_CONTRASENA", "otra-clave-789")
    assert "no es de administrador" in crear_administrador_inicial()
    sesion = cliente.post(
        "/auth/login",
        json={"correo": correo, "contrasena": "clave-rita-123"},
    )
    assert sesion.json()["rol"] == "reclutador"


def test_datos_demo_se_cargan_una_sola_vez_y_permiten_recorrer_el_aplicativo(
    cliente, base_migrada, monkeypatch
):
    from app.infrastructure.ai.simulado import ProveedorSimulado
    from app.interfaces.cli import datos_demo

    monkeypatch.setattr(datos_demo, "obtener_proveedor_ia", ProveedorSimulado)
    # Un dominio propio por ejecución, para no chocar con cargas anteriores en la misma base.
    dominio = f"demo-{uuid4().hex[:8]}.test"
    monkeypatch.setattr(datos_demo, "DOMINIO", dominio)
    monkeypatch.setattr(datos_demo, "MARCADOR", f"laura.gomez@{dominio}")

    mensaje = datos_demo.cargar_datos_demo("clave-demo-123")
    assert "11 postulaciones (11 análisis completados)" in mensaje
    assert datos_demo.cargar_datos_demo("clave-demo-123") == (
        "Los datos de demostración ya están cargados."
    )

    reclutadora = cliente.post(
        "/auth/login", json={"correo": f"laura.gomez@{dominio}", "contrasena": "clave-demo-123"}
    )
    assert reclutadora.json()["rol"] == "reclutador"
    token = reclutadora.json()["token_acceso"]
    vacantes = cliente.get(
        "/reclutador/vacantes", headers={"Authorization": f"Bearer {token}"}
    ).json()
    assert {v["estado"] for v in vacantes} == {"publicada", "borrador"}

    candidata = cliente.post(
        "/auth/login",
        json={"correo": f"valentina.rios@{dominio}", "contrasena": "clave-demo-123"},
    )
    token = candidata.json()["token_acceso"]
    mias = cliente.get(
        "/candidato/postulaciones", headers={"Authorization": f"Bearer {token}"}
    ).json()
    assert {p["estado"] for p in mias} == {"en_revision", "no_seleccionada"}


def test_eliminar_una_cuenta_pendiente_la_borra_y_libera_el_correo(cliente, admin, crear_cuenta):
    correo = f"pendiente-{uuid4().hex[:8]}@ejemplo.test"
    candidato_id = crear_cuenta(correo, estado="pendiente_verificacion")

    respuesta = cliente.delete(f"/admin/usuarios/{candidato_id}", headers=admin)

    assert respuesta.status_code == 204
    cuentas = cliente.get("/admin/usuarios", headers=admin).json()
    assert candidato_id not in {u["id"] for u in cuentas}
    # El correo queda libre para volver a registrarse.
    assert crear_cuenta(correo) != candidato_id


def test_no_se_elimina_un_reclutador_con_vacantes(cliente, admin, crear_cuenta, autenticar):
    correo = f"reclutador-vacantes-{uuid4().hex[:8]}@ejemplo.test"
    reclutador_id = crear_cuenta(correo, rol="reclutador")
    cliente.post(
        "/reclutador/vacantes",
        headers=autenticar(correo),
        json={"cargo": "Analista", "descripcion": "Análisis de datos", "requisitos": []},
    )

    respuesta = cliente.delete(f"/admin/usuarios/{reclutador_id}", headers=admin)

    assert respuesta.json()["error"]["codigo"] == "USUARIO_CON_VACANTES"
    assert reclutador_id in {u["id"] for u in cliente.get("/admin/usuarios", headers=admin).json()}


def test_vacantes_demo_no_crea_usuarios_ni_repite_vacantes(
    cliente, base_migrada, crear_cuenta, autenticar, monkeypatch
):
    from app.interfaces.cli import vacantes_demo

    dominio = f"{uuid4().hex[:8]}.ejemplo.test"
    monkeypatch.setattr(vacantes_demo, "DOMINIO", dominio)

    def contar_usuarios():
        with base_migrada.connect() as conexion:
            return conexion.execute(text("SELECT count(*) FROM usuario")).scalar_one()

    # Sin los reclutadores de demostración no hace nada.
    antes = contar_usuarios()
    assert vacantes_demo.cargar_vacantes_demo() is None
    assert contar_usuarios() == antes

    correos = [f"{usuario}@{dominio}" for _, usuario in vacantes_demo.RECLUTADORES]
    for correo in correos:
        crear_cuenta(correo, rol="reclutador")
    antes = contar_usuarios()
    assert "creadas: 8" in vacantes_demo.cargar_vacantes_demo()
    assert vacantes_demo.cargar_vacantes_demo() is None
    assert contar_usuarios() == antes

    for correo in correos:
        vacantes = cliente.get("/reclutador/vacantes", headers=autenticar(correo)).json()
        assert len(vacantes) == 4
        for vacante in vacantes:
            assert vacante["estado"] == "publicada"
            assert vacante["salario"] and vacante["modalidad"] and len(vacante["requisitos"]) == 4
