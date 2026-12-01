"""Hojas de vida y perfil del candidato.

RN-02: solo se admiten hojas de vida PDF o DOCX de máximo 5 MB. El tipo se comprueba
por el contenido del archivo, no por su extensión (T11).
"""

import enum
from dataclasses import dataclass

TAMANO_MAXIMO_BYTES = 5 * 1024 * 1024


class TipoDocumento(enum.StrEnum):
    PDF = "pdf"
    DOCX = "docx"


EXTENSIONES = {TipoDocumento.PDF: ".pdf", TipoDocumento.DOCX: ".docx"}


@dataclass(frozen=True)
class ArchivoHojaDeVida:
    """Archivo recibido. Vive solo en memoria mientras se procesa (Constitución 6)."""

    nombre: str
    contenido: bytes
    tipo: TipoDocumento
