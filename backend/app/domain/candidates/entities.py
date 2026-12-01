"""Hojas de vida y perfil del candidato.

RN-02: solo se admiten hojas de vida PDF o DOCX de máximo 5 MB. El tipo se comprueba
por el contenido del archivo, no por su extensión (T11).
"""

import enum
from dataclasses import dataclass, field
from datetime import datetime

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


@dataclass(frozen=True)
class TextoExtraido:
    """Texto visible de la hoja de vida y si se encontró texto oculto o en blanco."""

    texto: str
    hubo_texto_oculto: bool


@dataclass(frozen=True)
class DatosPerfil:
    """Perfil profesional estructurado, ya sin atributos protegidos (RF-09)."""

    telefono: str | None = None
    formacion: str | None = None
    experiencia: str | None = None
    certificaciones: str | None = None
    habilidades: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Perfil:
    candidato_id: int
    usuario_id: int
    datos: DatosPerfil
    requiere_revision: bool
    fecha_carga_hoja_de_vida: datetime | None
    fecha_ultima_actividad: datetime

    @property
    def tiene_hoja_de_vida(self) -> bool:
        return self.fecha_carga_hoja_de_vida is not None
