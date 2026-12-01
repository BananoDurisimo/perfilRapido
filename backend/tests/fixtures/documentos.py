"""Generadores de PDF y DOCX ficticios para las pruebas de extracción (T12).

El PDF se arma a mano (sin dependencias extra) con la fuente estándar Helvetica.
Cada línea indica texto, tamaño, color de relleno (0 = negro, 1 = blanco) y posición.
"""

import io
from dataclasses import dataclass

from docx import Document
from docx.shared import Pt, RGBColor


@dataclass(frozen=True)
class LineaPdf:
    texto: str
    tamano: float = 11
    gris: float = 0.0  # 0 negro, 1 blanco.
    x: float = 50
    y: float | None = None  # None: debajo de la anterior.


def _escapar(texto: str) -> str:
    return texto.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def crear_pdf(lineas: list[LineaPdf | str]) -> bytes:
    contenido = []
    y_actual = 780.0
    for linea in lineas:
        if isinstance(linea, str):
            linea = LineaPdf(linea)
        y = linea.y if linea.y is not None else y_actual
        y_actual = y - 16
        contenido.append(
            f"BT {linea.gris} g /F1 {linea.tamano} Tf {linea.x} {y} Td "
            f"({_escapar(linea.texto)}) Tj ET"
        )
    flujo = "\n".join(contenido).encode("latin-1")

    objetos = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
        b"<< /Length " + str(len(flujo)).encode() + b" >>\nstream\n" + flujo + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
    ]
    salida = io.BytesIO()
    salida.write(b"%PDF-1.4\n")
    posiciones = []
    for numero, objeto in enumerate(objetos, start=1):
        posiciones.append(salida.tell())
        salida.write(f"{numero} 0 obj\n".encode() + objeto + b"\nendobj\n")
    inicio_xref = salida.tell()
    salida.write(f"xref\n0 {len(objetos) + 1}\n0000000000 65535 f \n".encode())
    for posicion in posiciones:
        salida.write(f"{posicion:010d} 00000 n \n".encode())
    cierre = f"trailer\n<< /Size {len(objetos) + 1} /Root 1 0 R >>\nstartxref\n{inicio_xref}\n"
    salida.write(cierre.encode() + b"%%EOF\n")
    return salida.getvalue()


@dataclass(frozen=True)
class ParrafoDocx:
    texto: str
    oculto: bool = False
    blanco: bool = False
    tamano: float | None = None


def crear_docx(parrafos: list[ParrafoDocx | str], tabla: list[list[str]] | None = None) -> bytes:
    documento = Document()
    for parrafo in parrafos:
        if isinstance(parrafo, str):
            parrafo = ParrafoDocx(parrafo)
        run = documento.add_paragraph().add_run(parrafo.texto)
        if parrafo.oculto:
            run.font.hidden = True
        if parrafo.blanco:
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        if parrafo.tamano:
            run.font.size = Pt(parrafo.tamano)
    if tabla:
        tabla_docx = documento.add_table(rows=len(tabla), cols=len(tabla[0]))
        for i, fila in enumerate(tabla):
            for j, celda in enumerate(fila):
                tabla_docx.cell(i, j).text = celda
    salida = io.BytesIO()
    documento.save(salida)
    return salida.getvalue()
