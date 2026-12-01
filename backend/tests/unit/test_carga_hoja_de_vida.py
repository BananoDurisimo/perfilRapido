"""Pruebas de la carga y validación de la hoja de vida (T11: CP-07)."""

import io
import zipfile
from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient

from app.application.candidates.hoja_de_vida import ValidadorHojaDeVida
from app.application.candidates.perfil import ServicioPerfil
from app.domain.candidates.entities import TAMANO_MAXIMO_BYTES, TipoDocumento
from app.domain.candidates.errors import ArchivoDemasiadoGrande, ArchivoNoPermitido
from app.domain.users.entities import EstadoUsuario, NombreRol, Usuario
from app.infrastructure.anonymization.anonimizador import Anonimizador
from app.infrastructure.documents.extractor import ExtractorDocumentos
from app.infrastructure.documents.tipo_archivo import DetectorFiletype
from app.interfaces.api.dependencies import obtener_servicio_perfil
from app.interfaces.api.seguridad import obtener_usuario_actual
from app.main import app
from tests.dobles import RelojFijo, RepositorioCandidatosEnMemoria
from tests.fixtures.documentos import crear_pdf

PDF = crear_pdf(["Experiencia", "Analista de datos (2018-2021)"])
EXE = b"MZ\x90\x00" + b"\x00" * 200


def _docx() -> bytes:
    memoria = io.BytesIO()
    with zipfile.ZipFile(memoria, "w") as zip_docx:
        zip_docx.writestr("[Content_Types].xml", "<Types/>")
        zip_docx.writestr("word/document.xml", "<w:document/>")
    return memoria.getvalue()


@pytest.fixture
def validador():
    return ValidadorHojaDeVida(DetectorFiletype())


def test_acepta_pdf_y_docx(validador):
    assert validador.validar("hoja.pdf", PDF).tipo == TipoDocumento.PDF
    assert validador.validar("Hoja de Vida.DOCX", _docx()).tipo == TipoDocumento.DOCX


@pytest.mark.parametrize(
    ("nombre", "contenido"),
    [
        ("programa.pdf", EXE),  # Ejecutable renombrado.
        ("hoja.docx", PDF),  # PDF renombrado como DOCX.
        ("hoja.pdf", _docx()),  # DOCX renombrado como PDF.
        ("hoja.txt", b"texto plano"),
        ("hoja.pdf", b""),
    ],
)
def test_cp07_rechaza_formatos_no_permitidos_o_renombrados(validador, nombre, contenido):
    with pytest.raises(ArchivoNoPermitido):
        validador.validar(nombre, contenido)


def test_cp07_rechaza_archivos_mayores_a_5_mb(validador):
    with pytest.raises(ArchivoDemasiadoGrande):
        validador.validar("hoja.pdf", PDF + b"0" * TAMANO_MAXIMO_BYTES)


def test_acepta_exactamente_5_mb(validador):
    contenido = PDF + b"0" * (TAMANO_MAXIMO_BYTES - len(PDF))

    assert validador.validar("hoja.pdf", contenido).tipo == TipoDocumento.PDF


# --- Endpoint ---
@pytest.fixture(autouse=True)
def servicio_en_memoria():
    """El endpoint usa un perfil en memoria (sin base de datos)."""
    repo = RepositorioCandidatosEnMemoria()
    for usuario_id in (1, 2):
        repo.agregar_candidato(usuario_id)
    app.dependency_overrides[obtener_servicio_perfil] = lambda: ServicioPerfil(
        repo,
        ValidadorHojaDeVida(DetectorFiletype()),
        ExtractorDocumentos(),
        Anonimizador(),
        RelojFijo(),
    )
    yield repo
    app.dependency_overrides.pop(obtener_servicio_perfil, None)


@pytest.fixture
def cliente_candidato():
    candidato = Usuario(
        1, "Ana", "ana@ejemplo.test", NombreRol.CANDIDATO, EstadoUsuario.ACTIVO, True
    )
    app.dependency_overrides[obtener_usuario_actual] = lambda: candidato
    yield TestClient(app)
    app.dependency_overrides.pop(obtener_usuario_actual, None)


def _cargar(cliente, nombre, contenido):
    return cliente.put(
        "/candidato/hoja-de-vida",
        content=contenido,
        headers={"X-Nombre-Archivo": quote(nombre), "Content-Type": "application/octet-stream"},
    )


def test_endpoint_acepta_un_pdf(cliente_candidato):
    respuesta = _cargar(cliente_candidato, "Hoja de vida Ana Peña.pdf", PDF)

    assert respuesta.status_code == 200
    assert respuesta.json()["tiene_hoja_de_vida"] is True
    assert respuesta.json()["experiencia"] == "Analista de datos (2018-2021)"


def test_cp07_endpoint_rechaza_un_archivo_renombrado(cliente_candidato):
    respuesta = _cargar(cliente_candidato, "hoja.pdf", EXE)

    assert respuesta.status_code == 400
    assert respuesta.json()["error"]["codigo"] == "ARCHIVO_NO_PERMITIDO"


def test_cp07_endpoint_rechaza_mas_de_5_mb(cliente_candidato):
    respuesta = _cargar(cliente_candidato, "hoja.pdf", PDF + b"0" * TAMANO_MAXIMO_BYTES)

    assert respuesta.status_code == 400
    assert respuesta.json()["error"]["codigo"] == "ARCHIVO_DEMASIADO_GRANDE"


def test_solo_el_candidato_carga_hoja_de_vida():
    reclutador = Usuario(
        2, "Rita", "rita@ejemplo.test", NombreRol.RECLUTADOR, EstadoUsuario.ACTIVO, True
    )
    app.dependency_overrides[obtener_usuario_actual] = lambda: reclutador
    try:
        respuesta = _cargar(TestClient(app), "hoja.pdf", PDF)
    finally:
        app.dependency_overrides.pop(obtener_usuario_actual, None)

    assert respuesta.status_code == 403
