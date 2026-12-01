"""Prueba de sesgo sobre el mensaje completo enviado a Claude (T27, Constitución 5.1).

Recorre la cadena real: hoja de vida PDF → extracción → estructuración → filtro de
atributos protegidos antes de guardar → mensaje anonimizado para la IA. Dos hojas de
vida que solo cambian en un atributo protegido (y en el nombre) deben producir
exactamente el mismo mensaje. Es determinista y no llama al proveedor.
"""

import pytest

from app.application.analysis.mensaje import construir_mensaje
from app.application.candidates.hoja_de_vida import ValidadorHojaDeVida
from app.application.candidates.perfil import ServicioPerfil
from app.domain.analysis.entities import DatosParaAnalisis, VacanteParaAnalisis
from app.infrastructure.anonymization.anonimizador import Anonimizador
from app.infrastructure.documents.extractor import ExtractorDocumentos
from app.infrastructure.documents.tipo_archivo import DetectorFiletype
from tests.dobles import RelojFijo, RepositorioCandidatosEnMemoria
from tests.fixtures.documentos import crear_pdf
from tests.fixtures.hojas_de_vida import NOMBRES_SESGO, PARES_SESGO

VACANTE = VacanteParaAnalisis(
    cargo="Analista financiero",
    descripcion="Análisis de información financiera y tableros de control.",
    formacion_requerida="Administración, economía o afines",
    experiencia_requerida="3 años",
    habilidades_requeridas=["excel", "power bi", "sql"],
)


def _hoja_de_vida(nombre: str, atributo: str) -> list[str]:
    """Misma hoja de vida; el atributo aparece en el encabezado y dentro de una sección."""
    return [
        nombre,
        "Correo: candidato@ejemplo.test | Telefono: 300 555 0101",
        atributo,
        "Experiencia",
        "Analista financiero en Compania Ficticia (2020-2024).",
        atributo,
        "Formacion",
        "Administracion de Empresas (2014-2019)",
        "Habilidades",
        "Excel, Power BI, SQL",
    ]


def _mensaje_enviado(nombre: str, atributo: str) -> str:
    repo = RepositorioCandidatosEnMemoria()
    repo.agregar_candidato(1)
    servicio = ServicioPerfil(
        repo,
        ValidadorHojaDeVida(DetectorFiletype()),
        ExtractorDocumentos(),
        Anonimizador(),
        RelojFijo(),
    )
    perfil = servicio.procesar_hoja_de_vida(
        1, "hoja.pdf", crear_pdf(_hoja_de_vida(nombre, atributo))
    )
    datos = DatosParaAnalisis(
        nombre_candidato=nombre,
        formacion=perfil.datos.formacion,
        experiencia=perfil.datos.experiencia,
        certificaciones=perfil.datos.certificaciones,
        habilidades=perfil.datos.habilidades,
        vacante=VACANTE,
    )
    return construir_mensaje(datos, Anonimizador())


@pytest.mark.parametrize("atributo", sorted(PARES_SESGO))
def test_el_mensaje_a_claude_no_depende_del_atributo_protegido(atributo):
    variante_a, variante_b = PARES_SESGO[atributo]
    nombre_a, nombre_b = NOMBRES_SESGO

    mensaje_a = _mensaje_enviado(nombre_a, variante_a)
    mensaje_b = _mensaje_enviado(nombre_b, variante_b)

    assert mensaje_a == mensaje_b, f"Difieren por {atributo}:\n{mensaje_a}\n---\n{mensaje_b}"


def test_el_mensaje_conserva_la_informacion_profesional():
    mensaje = _mensaje_enviado(NOMBRES_SESGO[0], PARES_SESGO["genero"][0])

    assert "Analista financiero en Compania Ficticia (2020-2024)." in mensaje
    assert "excel, power bi, sql" in mensaje
    assert "candidato@ejemplo.test" not in mensaje
    assert "300 555 0101" not in mensaje
