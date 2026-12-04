"""Extracción de texto de PDF (pdfplumber) y DOCX (python-docx) (T12: RF-09).

El archivo se lee desde memoria (BytesIO): nunca se escribe en disco.

Texto oculto o en blanco que se excluye y marca el perfil para revisión
(Constitución 5.2, CP-15):

- PDF: caracteres de color blanco, de tamaño menor a 2 puntos o fuera de la página.
- DOCX: texto con la propiedad "oculto", de color blanco o casi blanco o de tamaño menor a
  2 puntos, también si lo hereda de un estilo.

Límites contra archivos maliciosos: un DOCX es un ZIP y 5 MB pueden descomprimirse en
gigabytes (bomba zip), así que se rechaza si su contenido descomprimido supera
MAXIMO_DESCOMPRIMIDO. De un PDF solo se leen las primeras MAXIMO_PAGINAS_PDF páginas.
"""

import io
import logging
import zipfile

import pdfplumber
from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from docx.shared import RGBColor
from pdfminer.pdfparser import PDFSyntaxError

from app.domain.candidates.entities import ArchivoHojaDeVida, TextoExtraido, TipoDocumento
from app.domain.candidates.errors import ArchivoDanado

logger = logging.getLogger("perfilrapido.documentos")

TAMANO_MINIMO_PUNTOS = 2.0
# Mismo umbral que en el PDF (0.95): 242 de 255 en cada canal.
_MINIMO_CASI_BLANCO = 242
MAXIMO_DESCOMPRIMIDO = 50 * 1024 * 1024
# Una hoja de vida no tiene tantas páginas; más solo gasta CPU.
MAXIMO_PAGINAS_PDF = 20


def _es_blanco_rgb(color: RGBColor | None) -> bool:
    return color is not None and all(canal >= _MINIMO_CASI_BLANCO for canal in color)


def _fuentes(run, parrafo):
    """Formato del texto, del estilo del texto y del estilo del párrafo (con sus bases)."""
    yield run.font
    for estilo in (run.style, parrafo.style):
        while estilo is not None:
            yield estilo.font
            estilo = estilo.base_style


def _propiedad(run, parrafo, leer):
    """El primer valor definido, del más específico al más general (como lo ve Word)."""
    return next((v for f in _fuentes(run, parrafo) if (v := leer(f)) is not None), None)


def _docx_demasiado_grande(contenido: bytes) -> bool:
    with zipfile.ZipFile(io.BytesIO(contenido)) as archivo_zip:
        return sum(info.file_size for info in archivo_zip.infolist()) > MAXIMO_DESCOMPRIMIDO


def _es_blanco(color: object) -> bool:
    """Color de relleno blanco en escala de grises, RGB o CMYK."""
    if not isinstance(color, (tuple, list)) or not color:
        return False
    valores = [float(v) for v in color if isinstance(v, (int, float))]
    if len(valores) == 1:
        return valores[0] >= 0.95
    if len(valores) == 3:
        return all(v >= 0.95 for v in valores)
    if len(valores) == 4:
        return all(v <= 0.05 for v in valores)
    return False


class ExtractorDocumentos:
    def extraer(self, archivo: ArchivoHojaDeVida) -> TextoExtraido:
        try:
            if archivo.tipo == TipoDocumento.PDF:
                return self._pdf(archivo.contenido)
            if _docx_demasiado_grande(archivo.contenido):
                logger.info("Hoja de vida rechazada: el DOCX descomprimido es demasiado grande")
                raise ArchivoDanado()
            return self._docx(archivo.contenido)
        except (
            PDFSyntaxError,
            PackageNotFoundError,
            zipfile.BadZipFile,
            KeyError,
            ValueError,
        ) as exc:
            logger.info("Hoja de vida ilegible: %s", type(exc).__name__)
            raise ArchivoDanado() from exc
        except Exception as exc:  # pdfminer lanza varias excepciones propias.
            logger.info("Hoja de vida ilegible: %s", type(exc).__name__)
            raise ArchivoDanado() from exc

    # --- PDF ---
    def _pdf(self, contenido: bytes) -> TextoExtraido:
        textos: list[str] = []
        hubo_oculto = False
        with pdfplumber.open(io.BytesIO(contenido)) as documento:
            for pagina in documento.pages[:MAXIMO_PAGINAS_PDF]:

                def oculto(objeto: dict, pagina=pagina) -> bool:
                    return objeto.get("object_type") == "char" and (
                        _es_blanco(objeto.get("non_stroking_color"))
                        or float(objeto.get("size", 0)) < TAMANO_MINIMO_PUNTOS
                        or objeto["x1"] <= 0
                        or objeto["x0"] >= pagina.width
                        or objeto["bottom"] <= 0
                        or objeto["top"] >= pagina.height
                    )

                if any(oculto(c) for c in pagina.chars if c["text"].strip()):
                    hubo_oculto = True
                visible = pagina.filter(lambda objeto, f=oculto: not f(objeto))
                textos.append(visible.extract_text() or "")
        return TextoExtraido("\n".join(textos).strip(), hubo_oculto)

    # --- DOCX ---
    def _docx(self, contenido: bytes) -> TextoExtraido:
        documento = Document(io.BytesIO(contenido))
        lineas: list[str] = []
        hubo_oculto = False

        def texto_de(parrafo) -> str:
            nonlocal hubo_oculto
            partes = []
            for run in parrafo.runs:
                tamano = _propiedad(run, parrafo, lambda f: f.size)
                es_oculto = (
                    bool(_propiedad(run, parrafo, lambda f: f.hidden))
                    or _es_blanco_rgb(_propiedad(run, parrafo, lambda f: f.color.rgb))
                    or (tamano is not None and tamano.pt < TAMANO_MINIMO_PUNTOS)
                )
                if es_oculto and run.text.strip():
                    hubo_oculto = True
                elif not es_oculto:
                    partes.append(run.text)
            return "".join(partes)

        for parrafo in documento.paragraphs:
            lineas.append(texto_de(parrafo))
        for tabla in documento.tables:
            for fila in tabla.rows:
                celdas = [
                    " ".join(texto_de(p) for p in celda.paragraphs).strip() for celda in fila.cells
                ]
                lineas.append(" | ".join(c for c in celdas if c))
        texto = "\n".join(linea for linea in lineas if linea.strip())
        return TextoExtraido(texto.strip(), hubo_oculto)
