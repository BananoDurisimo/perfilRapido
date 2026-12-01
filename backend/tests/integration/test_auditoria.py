"""Auditoría y borrado por inactividad contra PostgreSQL (T18: CP-14 y RF-16)."""

from urllib.parse import quote
from uuid import uuid4

import pytest
from sqlalchemy import text

from app.interfaces.cli.borrar_inactivos import main as borrar_inactivos
from tests.fixtures.documentos import crear_pdf
from tests.integration.conftest import requiere_base

pytestmark = requiere_base


def _correo(prefijo: str) -> str:
    return f"{prefijo}-{uuid4().hex[:8]}@ejemplo.test"


def _auditoria(base, elemento: str) -> list[tuple]:
    with base.connect() as conexion:
        return [
            tuple(f)
            for f in conexion.execute(
                text(
                    "SELECT usuario_id, operacion FROM auditoria "
                    "WHERE elemento_afectado = :e ORDER BY id"
                ),
                {"e": elemento},
            )
        ]


@pytest.fixture
def admin(crear_cuenta, autenticar):
    correo = _correo("admin")
    crear_cuenta(correo, rol="administrador")
    return autenticar(correo)


def test_cp14_reclutador_consulta_un_perfil(cliente, crear_cuenta, autenticar, base_migrada):
    correo_r, correo_c = _correo("reclutador"), _correo("candidato")
    reclutador_id = crear_cuenta(correo_r, rol="reclutador")
    candidato_usuario = crear_cuenta(correo_c)
    reclutador, candidato = autenticar(correo_r), autenticar(correo_c)
    vacante = cliente.post(
        "/reclutador/vacantes",
        headers=reclutador,
        json={"cargo": "Analista", "descripcion": "Vacante ficticia de prueba."},
    ).json()["id"]
    cliente.post(f"/reclutador/vacantes/{vacante}/publicar", headers=reclutador)
    cliente.put(
        "/candidato/hoja-de-vida",
        content=crear_pdf(["Experiencia", "Analista de datos"]),
        headers=candidato | {"X-Nombre-Archivo": quote("hoja.pdf")},
    )
    postulacion = cliente.post(
        "/candidato/postulaciones", headers=candidato, json={"vacante_id": vacante}
    ).json()["id"]

    respuesta = cliente.get(f"/reclutador/postulaciones/{postulacion}", headers=reclutador)

    assert respuesta.status_code == 200
    with base_migrada.connect() as conexion:
        candidato_id = conexion.execute(
            text("SELECT id FROM candidato WHERE usuario_id = :u"), {"u": candidato_usuario}
        ).scalar_one()
    assert (reclutador_id, "consulta") in _auditoria(base_migrada, f"candidato:{candidato_id}")


def test_el_propio_candidato_y_su_registro_quedan_auditados(cliente, base_migrada):
    correo = _correo("registro")
    registro = cliente.post(
        "/auth/registro",
        json={
            "nombre": "Candidata Ficticia",
            "correo": correo,
            "contrasena": "clave-segura-123",
            "acepta_politica": True,
        },
    )
    assert registro.status_code == 201
    with base_migrada.connect() as conexion:
        usuario_id = conexion.execute(
            text("SELECT id FROM usuario WHERE correo = :c"), {"c": correo}
        ).scalar_one()
    assert _auditoria(base_migrada, f"usuario:{usuario_id}") == [(usuario_id, "creacion")]


def test_borrado_por_inactividad_de_mas_de_12_meses(crear_cuenta, base_migrada):
    inactivo = crear_cuenta(_correo("inactivo"))
    activo = crear_cuenta(_correo("activo"))
    with base_migrada.begin() as conexion:
        conexion.execute(
            text(
                "UPDATE candidato SET fecha_ultima_actividad = now() - interval '13 months' "
                "WHERE usuario_id = :u"
            ),
            {"u": inactivo},
        )
        candidato_inactivo = conexion.execute(
            text("SELECT id FROM candidato WHERE usuario_id = :u"), {"u": inactivo}
        ).scalar_one()

    assert borrar_inactivos() >= 1

    with base_migrada.connect() as conexion:
        quedan = set(
            conexion.execute(
                text("SELECT id FROM usuario WHERE id IN (:a, :b)"), {"a": inactivo, "b": activo}
            ).scalars()
        )
    assert quedan == {activo}
    assert (None, "eliminacion_por_inactividad") in _auditoria(
        base_migrada, f"candidato:{candidato_inactivo}"
    )


def test_solo_el_administrador_consulta_la_auditoria(cliente, admin, crear_cuenta, autenticar):
    correo = _correo("reclutador")
    crear_cuenta(correo, rol="reclutador")
    reclutador = autenticar(correo)

    assert cliente.get("/admin/auditoria", headers=reclutador).status_code == 403

    respuesta = cliente.get(
        "/admin/auditoria", headers=admin, params={"operacion": "creacion", "limite": 5}
    )
    assert respuesta.status_code == 200
    pagina = respuesta.json()
    assert pagina["total"] >= len(pagina["registros"])
    assert len(pagina["registros"]) <= 5
    assert all(r["operacion"] == "creacion" for r in pagina["registros"])
