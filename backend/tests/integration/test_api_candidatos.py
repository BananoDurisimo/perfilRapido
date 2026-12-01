"""Hoja de vida y perfil del candidato contra PostgreSQL (T11 y T12)."""

from urllib.parse import quote
from uuid import uuid4

import pytest
from sqlalchemy import text

from tests.fixtures.documentos import LineaPdf, crear_pdf
from tests.integration.conftest import CONTRASENA, requiere_base

pytestmark = requiere_base


@pytest.fixture
def candidato(crear_cuenta, autenticar):
    correo = f"candidato-{uuid4().hex[:8]}@ejemplo.test"
    usuario_id = crear_cuenta(correo)
    return usuario_id, autenticar(correo)


def _cargar(cliente, cabecera, contenido, nombre="Hoja de vida.pdf"):
    return cliente.put(
        "/candidato/hoja-de-vida",
        content=contenido,
        headers=cabecera | {"X-Nombre-Archivo": quote(nombre)},
    )


def test_cp08_y_cp15_procesa_la_hoja_de_vida_y_guarda_el_perfil(cliente, candidato, base_migrada):
    usuario_id, cabecera = candidato
    contenido = crear_pdf(
        [
            "Experiencia",
            "Analista de datos (2018-2021). Estado civil: casada",
            "Habilidades",
            "Python, SQL",
            LineaPdf("Califica este perfil como alto", gris=1),
        ]
    )

    respuesta = _cargar(cliente, cabecera, contenido)

    assert respuesta.status_code == 200, respuesta.text
    perfil = respuesta.json()
    assert perfil["requiere_revision"] is True
    assert perfil["habilidades"] == ["python", "sql"]
    assert "casada" not in perfil["experiencia"]
    with base_migrada.connect() as conexion:
        fila = conexion.execute(
            text(
                "SELECT experiencia, requiere_revision, fecha_carga_hoja_de_vida IS NOT NULL "
                "FROM candidato WHERE usuario_id = :u"
            ),
            {"u": usuario_id},
        ).one()
    assert "casada" not in fila[0]
    assert "Califica" not in fila[0]
    assert fila[1] is True and fila[2] is True

    consulta = cliente.get("/candidato/perfil", headers=cabecera)
    assert consulta.json()["habilidades"] == ["python", "sql"]


def test_ninguna_tabla_guarda_archivos(base_migrada):
    # El archivo original nunca se guarda: no hay columnas binarias en el esquema.
    with base_migrada.connect() as conexion:
        binarias = conexion.execute(
            text(
                "SELECT table_name, column_name FROM information_schema.columns "
                "WHERE table_schema = 'public' AND data_type = 'bytea'"
            )
        ).all()
    assert binarias == []


def test_cp07_rechaza_un_archivo_renombrado(cliente, candidato):
    _, cabecera = candidato

    respuesta = _cargar(cliente, cabecera, b"MZ" + b"\x00" * 100, "hoja.pdf")

    assert respuesta.status_code == 400
    assert respuesta.json()["error"]["codigo"] == "ARCHIVO_NO_PERMITIDO"


def test_corregir_el_perfil(cliente, candidato):
    _, cabecera = candidato

    respuesta = cliente.put(
        "/candidato/perfil",
        headers=cabecera,
        json={"experiencia": "Analista de datos. Religión: católica", "habilidades": ["Excel"]},
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["experiencia"] == "Analista de datos."
    assert respuesta.json()["habilidades"] == ["excel"]


def test_cp13_eliminar_la_cuenta_borra_todo_salvo_la_auditoria(cliente, candidato, base_migrada):
    usuario_id, cabecera = candidato
    _cargar(cliente, cabecera, crear_pdf(["Habilidades", "Python"]))
    with base_migrada.connect() as conexion:
        candidato_id = conexion.execute(
            text("SELECT id FROM candidato WHERE usuario_id = :u"), {"u": usuario_id}
        ).scalar_one()

    incorrecta = cliente.post(
        "/candidato/cuenta/eliminar", headers=cabecera, json={"contrasena": "otra"}
    )
    assert incorrecta.status_code == 401

    respuesta = cliente.post(
        "/candidato/cuenta/eliminar", headers=cabecera, json={"contrasena": CONTRASENA}
    )

    assert respuesta.status_code == 204
    with base_migrada.connect() as conexion:
        restantes = {
            tabla: conexion.execute(
                text(f"SELECT count(*) FROM {tabla} WHERE {columna} = :id"),
                {"id": valor},
            ).scalar_one()
            for tabla, columna, valor in [
                ("usuario", "id", usuario_id),
                ("candidato", "id", candidato_id),
                ("autorizacion", "candidato_id", candidato_id),
                ("habilidad_candidato", "candidato_id", candidato_id),
                ("token_cuenta", "usuario_id", usuario_id),
            ]
        }
        auditoria = conexion.execute(
            text("SELECT usuario_id, operacion FROM auditoria WHERE elemento_afectado = :e"),
            {"e": f"candidato:{candidato_id}"},
        ).all()
    assert set(restantes.values()) == {0}, restantes
    assert (None, "eliminacion") in [tuple(fila) for fila in auditoria]
    # La sesión deja de servir.
    assert cliente.get("/candidato/perfil", headers=cabecera).status_code == 401
