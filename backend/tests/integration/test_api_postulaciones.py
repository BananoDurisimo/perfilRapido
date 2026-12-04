"""Postulaciones contra PostgreSQL (T15: CP-09, CP-10 y CP-12)."""

from urllib.parse import quote
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.domain.analysis.entities import EstadoAnalisis, NivelCoincidencia, ResultadoAnalisis
from app.domain.analysis.errors import RespuestaIAInvalida
from app.interfaces.api.dependencies import crear_servicio_analisis, obtener_enviador_correo
from app.main import app
from tests.dobles import CorreoEnMemoria
from tests.fixtures.documentos import crear_pdf
from tests.integration.conftest import requiere_base

pytestmark = requiere_base


def _correo(prefijo: str) -> str:
    return f"{prefijo}-{uuid4().hex[:8]}@ejemplo.test"


@pytest.fixture
def reclutador(crear_cuenta, autenticar):
    correo = _correo("reclutador")
    crear_cuenta(correo, rol="reclutador")
    return autenticar(correo)


@pytest.fixture
def crear_candidato(cliente, crear_cuenta, autenticar):
    def _crear(con_hoja: bool = True) -> dict[str, str]:
        correo = _correo("candidato")
        crear_cuenta(correo)
        cabecera = autenticar(correo)
        if con_hoja:
            respuesta = cliente.put(
                "/candidato/hoja-de-vida",
                content=crear_pdf(["Experiencia", "Analista de datos", "Habilidades", "SQL"]),
                headers=cabecera | {"X-Nombre-Archivo": quote("hoja.pdf")},
            )
            assert respuesta.status_code == 200, respuesta.text
        return cabecera

    return _crear


@pytest.fixture
def vacante(cliente, reclutador):
    creada = cliente.post(
        "/reclutador/vacantes",
        headers=reclutador,
        json={"cargo": "Analista de datos", "descripcion": "Vacante ficticia de prueba."},
    ).json()
    cliente.post(f"/reclutador/vacantes/{creada['id']}/publicar", headers=reclutador)
    return creada["id"]


def _postular(cliente, cabecera, vacante_id):
    return cliente.post(
        "/candidato/postulaciones", headers=cabecera, json={"vacante_id": vacante_id}
    )


def test_cp09_segunda_postulacion_rechazada(cliente, crear_candidato, vacante):
    candidato = crear_candidato()

    primera = _postular(cliente, candidato, vacante)
    segunda = _postular(cliente, candidato, vacante)

    assert primera.status_code == 201
    assert primera.json()["estado"] == "recibida"
    assert segunda.status_code == 409
    assert segunda.json()["error"]["codigo"] == "POSTULACION_DUPLICADA"


def test_sin_hoja_de_vida_no_se_postula(cliente, crear_candidato, vacante):
    respuesta = _postular(cliente, crear_candidato(con_hoja=False), vacante)

    assert respuesta.status_code == 400
    assert respuesta.json()["error"]["codigo"] == "SIN_HOJA_DE_VIDA"


def test_cp10_candidato_consulta_postulaciones_ajenas(cliente, crear_candidato, vacante):
    duena = crear_candidato()
    otra = crear_candidato()
    postulacion_id = _postular(cliente, duena, vacante).json()["id"]

    propia = cliente.get(f"/candidato/postulaciones/{postulacion_id}", headers=duena)
    ajena = cliente.get(f"/candidato/postulaciones/{postulacion_id}", headers=otra)

    assert propia.status_code == 200
    assert set(propia.json()) == {  # Sin análisis.
        "id",
        "vacante_id",
        "cargo",
        "cargo_traducido",
        "estado",
        "fecha",
        "novedad",
        "fecha_cambio_estado",
        "citacion",
    }
    assert ajena.status_code == 403
    assert cliente.get("/candidato/postulaciones", headers=otra).json() == []


def test_cp12_candidato_intenta_cambiar_un_estado(cliente, crear_candidato, vacante):
    candidato = crear_candidato()
    postulacion_id = _postular(cliente, candidato, vacante).json()["id"]

    respuesta = cliente.put(
        f"/reclutador/postulaciones/{postulacion_id}/estado",
        headers=candidato,
        json={"estado": "seleccionada"},
    )

    assert respuesta.status_code == 403


def test_el_reclutador_lista_filtra_y_cambia_el_estado(
    cliente, crear_candidato, vacante, reclutador, base_migrada
):
    postulacion_id = _postular(cliente, crear_candidato(), vacante).json()["id"]

    listado = cliente.get(f"/reclutador/vacantes/{vacante}/postulaciones", headers=reclutador)
    assert [p["id"] for p in listado.json()] == [postulacion_id]

    cambio = cliente.put(
        f"/reclutador/postulaciones/{postulacion_id}/estado",
        headers=reclutador,
        json={"estado": "en_revision"},
    )
    assert cambio.json()["estado"] == "en_revision"

    filtrado = cliente.get(
        f"/reclutador/vacantes/{vacante}/postulaciones",
        params={"estado": "recibida"},
        headers=reclutador,
    )
    assert filtrado.json() == []
    with base_migrada.connect() as conexion:
        operaciones = (
            conexion.execute(
                text("SELECT operacion FROM auditoria WHERE elemento_afectado = :e ORDER BY id"),
                {"e": f"postulacion:{postulacion_id}"},
            )
            .scalars()
            .all()
        )
    assert operaciones == ["creacion", "modificacion"]


def test_t16_analisis_guardado_con_claude_simulado(cliente, crear_candidato, vacante, base_migrada):
    postulacion_id = _postular(cliente, crear_candidato(), vacante).json()["id"]
    resultado = ResultadoAnalisis(
        "Resumen ficticio", ["sql"], NivelCoincidencia.MEDIO, "Cumple SQL."
    )

    class Proveedor:
        def __init__(self, respuesta):
            self.respuesta, self.mensajes = respuesta, []

        def analizar(self, mensaje):
            self.mensajes.append(mensaje)
            if isinstance(self.respuesta, Exception):
                raise self.respuesta
            return self.respuesta

    with Session(base_migrada) as sesion:
        fallido = crear_servicio_analisis(sesion, Proveedor(RespuestaIAInvalida("x")))
        assert fallido.analizar(postulacion_id).estado == EstadoAnalisis.ERROR

        proveedor = Proveedor(resultado)
        analisis = crear_servicio_analisis(sesion, proveedor).analizar(postulacion_id)

    assert analisis.estado == EstadoAnalisis.COMPLETADO
    assert "Analista de datos" in proveedor.mensajes[0]
    with base_migrada.connect() as conexion:
        fila = conexion.execute(
            text(
                "SELECT estado, nivel_coincidencia, habilidades_detectadas FROM analisis "
                "WHERE postulacion_id = :p"
            ),
            {"p": postulacion_id},
        ).one()
    assert tuple(fila) == ("completado", "medio", ["sql"])


def test_el_candidato_se_entera_de_los_cambios_de_estado(
    cliente, crear_candidato, vacante, reclutador
):
    candidato, otro = crear_candidato(), crear_candidato()
    postulacion_id = _postular(cliente, candidato, vacante).json()["id"]
    novedades = "/candidato/postulaciones/novedades"
    assert cliente.get(novedades, headers=candidato).json() == {"cantidad": 0}

    cliente.put(
        f"/reclutador/postulaciones/{postulacion_id}/estado",
        headers=reclutador,
        json={"estado": "en_revision"},
    )

    assert cliente.get(novedades, headers=candidato).json() == {"cantidad": 1}
    fila = cliente.get("/candidato/postulaciones", headers=candidato).json()[0]
    assert fila["novedad"] is True and fila["fecha_cambio_estado"]

    vistas = {"ids": [postulacion_id]}
    assert cliente.post(f"{novedades}/vistas", headers=otro, json=vistas).status_code == 204
    assert cliente.get(novedades, headers=candidato).json() == {"cantidad": 1}
    assert cliente.post(f"{novedades}/vistas", headers=candidato, json=vistas).status_code == 204
    assert cliente.get(novedades, headers=candidato).json() == {"cantidad": 0}
    assert cliente.get(novedades, headers=reclutador).status_code == 403


def test_el_reclutador_lista_las_postulaciones_de_todas_sus_vacantes(
    cliente, crear_candidato, vacante, reclutador, crear_cuenta, autenticar
):
    candidato = crear_candidato()
    postulacion_id = _postular(cliente, candidato, vacante).json()["id"]
    correo = _correo("reclutador")
    crear_cuenta(correo, rol="reclutador")

    propias = cliente.get("/reclutador/postulaciones", headers=reclutador)
    ajenas = cliente.get("/reclutador/postulaciones", headers=autenticar(correo))

    assert [(p["id"], p["cargo"]) for p in propias.json()] == [
        (postulacion_id, "Analista de datos")
    ]
    assert ajenas.json() == []
    assert cliente.get("/reclutador/postulaciones", headers=candidato).status_code == 403


def test_la_decision_del_reclutador_se_avisa_por_correo(
    cliente, crear_candidato, vacante, reclutador
):
    correo = CorreoEnMemoria()
    app.dependency_overrides[obtener_enviador_correo] = lambda: correo
    try:
        candidato = crear_candidato()
        postulacion_id = _postular(cliente, candidato, vacante).json()["id"]
        ruta = f"/reclutador/postulaciones/{postulacion_id}/estado"
        encuentro = {
            "direccion": "Calle 10 # 5-20",
            "fecha": "2099-12-10",
            "hora": "14:30",
            "telefono": "300 111 2233",
        }

        def cambiar(**cuerpo):
            return cliente.put(ruta, headers=reclutador, json=cuerpo)

        sin_datos = cambiar(estado="seleccionada")
        assert sin_datos.status_code == 400
        assert sin_datos.json()["error"]["codigo"] == "ENCUENTRO_REQUERIDO"
        for malo in ({"direccion": "Calle\n10"}, {"telefono": "abc"}, {"fecha": "mañana"}):
            invalida = cambiar(estado="seleccionada", encuentro={**encuentro, **malo})
            assert invalida.status_code in (400, 422)
        pasado = cambiar(estado="seleccionada", encuentro={**encuentro, "fecha": "2020-01-01"})
        assert pasado.json()["error"]["codigo"] == "ENCUENTRO_EN_EL_PASADO"
        assert correo.enviados == []

        assert cambiar(estado="seleccionada", encuentro=encuentro).json()["estado"] == (
            "seleccionada"
        )
        assert correo.enviados[-1][2] == "Analista de datos"
        assert correo.enviados[-1][3].direccion == "Calle 10 # 5-20"

        # El candidato ve en «Mis postulaciones» la misma citación del correo.
        [mia] = cliente.get("/candidato/postulaciones", headers=candidato).json()
        assert mia["citacion"] == {**encuentro, "hora": "14:30:00"}
        # Nadie más la ve: otro candidato no tiene acceso a esa postulación.
        ajena = cliente.get(f"/candidato/postulaciones/{postulacion_id}", headers=crear_candidato())
        assert ajena.status_code in (403, 404)

        correo.falla = True
        fallo = cambiar(estado="no_seleccionada")
        assert fallo.status_code == 503
        assert fallo.json()["error"]["codigo"] == "CORREO_DE_ESTADO_NO_ENVIADO"
        detalle = cliente.get(f"/reclutador/postulaciones/{postulacion_id}", headers=reclutador)
        assert detalle.json()["estado"] == "seleccionada"

        correo.falla = False
        assert cambiar(estado="no_seleccionada").status_code == 200
        assert len(correo.enviados) == 2
        [mia] = cliente.get("/candidato/postulaciones", headers=candidato).json()
        assert mia["citacion"] is None
    finally:
        app.dependency_overrides.pop(obtener_enviador_correo, None)
