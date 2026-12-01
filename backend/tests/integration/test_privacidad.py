"""Revisión de privacidad de logs, errores y respuestas (T27, Constitución 3.3 y 6).

Recorre el flujo completo del candidato contra PostgreSQL capturando todos los logs de
la aplicación **sin** el filtro de enmascarado (el filtro es solo una segunda barrera)
y comprueba que ningún dato personal del candidato aparece en ellos ni en las
respuestas de error.
"""

import logging
from urllib.parse import parse_qs, quote, urlparse
from uuid import uuid4

import pytest

from app.domain.analysis.entities import NivelCoincidencia, ResultadoAnalisis
from app.interfaces.api.dependencies import obtener_enviador_correo, obtener_proveedor_ia
from app.main import app
from tests.fixtures.documentos import crear_pdf
from tests.integration.conftest import requiere_base

pytestmark = requiere_base

NOMBRE = "Valentina Ospina Quintero"
TELEFONO = "310 765 4321"
DOCUMENTO = "1.098.765.432"


@pytest.fixture
def logs_sin_filtro():
    """Captura los mensajes tal como los escribe el código, antes de enmascarar."""
    registros: list[str] = []

    class Captura(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            registros.append(record.getMessage())

    manejador = Captura(level=logging.DEBUG)
    logger = logging.getLogger("perfilrapido")
    logger.addHandler(manejador)
    yield registros
    logger.removeHandler(manejador)


def test_ningun_dato_personal_en_logs_ni_errores(
    cliente, crear_cuenta, autenticar, logs_sin_filtro
):
    correo = f"valentina-{uuid4().hex[:8]}@ejemplo.test"
    enlaces: list[str] = []

    class Correo:
        def enviar_verificacion(self, nombre, destino, enlace):
            enlaces.append(enlace)

    class Claude:
        def analizar(self, mensaje):
            assert correo not in mensaje and TELEFONO not in mensaje and "Valentina" not in mensaje
            return ResultadoAnalisis("Resumen", ["sql"], NivelCoincidencia.MEDIO, "Explicación")

    app.dependency_overrides[obtener_enviador_correo] = Correo
    app.dependency_overrides[obtener_proveedor_ia] = Claude
    respuestas_de_error: list[str] = []
    try:
        # Registro, verificación e inicio de sesión (con un intento fallido).
        cliente.post(
            "/auth/registro",
            json={
                "nombre": NOMBRE,
                "correo": correo,
                "contrasena": "clave-segura-123",
                "acepta_politica": True,
            },
        )
        duplicado = cliente.post(
            "/auth/registro",
            json={
                "nombre": NOMBRE,
                "correo": correo,
                "contrasena": "clave-segura-123",
                "acepta_politica": True,
            },
        )
        respuestas_de_error.append(duplicado.text)
        token = parse_qs(urlparse(enlaces[-1]).query)["token"][0]
        cliente.post("/auth/verificar-correo", json={"token": token})
        fallido = cliente.post(
            "/auth/login", json={"correo": correo, "contrasena": "clave-equivocada"}
        )
        respuestas_de_error.append(fallido.text)
        cabecera = autenticar(correo, "clave-segura-123")

        # Hoja de vida con datos personales y una postulación con análisis.
        cliente.put(
            "/candidato/hoja-de-vida",
            content=crear_pdf(
                [
                    NOMBRE,
                    f"Telefono: {TELEFONO} | C.C. {DOCUMENTO} | Correo: {correo}",
                    "Experiencia",
                    "Analista de datos (2019-2024)",
                    "Habilidades",
                    "SQL",
                ]
            ),
            headers=cabecera | {"X-Nombre-Archivo": quote(f"Hoja de vida {NOMBRE}.pdf")},
        )
        invalido = cliente.put(
            "/candidato/perfil",
            headers=cabecera,
            json={"telefono": "x" * 31, "experiencia": correo},
        )
        respuestas_de_error.append(invalido.text)

        correo_r = f"reclutador-{uuid4().hex[:8]}@ejemplo.test"
        crear_cuenta(correo_r, rol="reclutador")
        reclutador = autenticar(correo_r)
        vacante = cliente.post(
            "/reclutador/vacantes",
            headers=reclutador,
            json={"cargo": "Analista", "descripcion": "Vacante ficticia de prueba."},
        ).json()["id"]
        cliente.post(f"/reclutador/vacantes/{vacante}/publicar", headers=reclutador)
        postulacion = cliente.post(
            "/candidato/postulaciones", headers=cabecera, json={"vacante_id": vacante}
        ).json()["id"]
        detalle = cliente.get(f"/reclutador/postulaciones/{postulacion}", headers=reclutador)
        assert detalle.json()["analisis"]["estado"] == "completado"
    finally:
        app.dependency_overrides.pop(obtener_enviador_correo, None)
        app.dependency_overrides.pop(obtener_proveedor_ia, None)

    texto_logs = "\n".join(logs_sin_filtro)
    assert logs_sin_filtro, "No se capturaron logs: la prueba no estaría revisando nada."
    for dato in [correo, NOMBRE, "Valentina", TELEFONO, DOCUMENTO, "clave-segura-123"]:
        assert dato not in texto_logs, f"El log contiene un dato personal: {dato}"
        for respuesta in respuestas_de_error:
            assert dato not in respuesta, f"Una respuesta de error contiene: {dato}"
