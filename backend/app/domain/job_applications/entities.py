"""Postulaciones (T15: RF-11, RF-12 y RF-15).

Estados (PROJECT_SPEC.md sección 12): recibida, en revisión, seleccionada o no
seleccionada. Solo un reclutador cambia el estado, siempre de forma manual: el
sistema no toma decisiones automáticas (Constitución 5.3).
"""

import enum
from dataclasses import dataclass, field
from datetime import date, datetime, time

from app.domain.analysis.entities import Analisis, EstadoAnalisis, NivelCoincidencia

# Máximo de postulaciones por consulta del reclutador: la respuesta nunca crece sin límite.
MAXIMO_POR_PAGINA = 500


class EstadoPostulacion(enum.StrEnum):
    RECIBIDA = "recibida"
    EN_REVISION = "en_revision"
    SELECCIONADA = "seleccionada"
    NO_SELECCIONADA = "no_seleccionada"


@dataclass(frozen=True)
class Encuentro:
    """Citación que recibe por correo el candidato seleccionado.

    Se guarda con la postulación para que el candidato la vuelva a consultar en «Mis
    postulaciones». Son datos del reclutador (lugar y teléfono de contacto), no del
    candidato, y se borran con la postulación.
    """

    direccion: str
    fecha: date
    hora: time
    telefono: str


@dataclass(frozen=True)
class Postulacion:
    id: int
    candidato_id: int
    vacante_id: int
    estado: EstadoPostulacion
    fecha: datetime


@dataclass(frozen=True)
class PostulacionDelCandidato:
    """Lo que ve el candidato (RF-12): sin análisis ni nivel de coincidencia.

    `novedad` indica que el reclutador cambió el estado y el candidato no lo ha visto.
    """

    id: int
    vacante_id: int
    cargo: str
    estado: EstadoPostulacion
    fecha: datetime
    novedad: bool = False
    fecha_cambio_estado: datetime | None = None
    cargo_traducido: dict[str, str] | None = None
    # Solo si está seleccionada: la misma citación que le llegó por correo.
    citacion: Encuentro | None = None


@dataclass(frozen=True)
class PostulacionParaReclutador:
    """Fila del listado del reclutador, con el estado y el nivel del análisis."""

    id: int
    vacante_id: int
    candidato_id: int
    nombre_candidato: str
    estado: EstadoPostulacion
    fecha: datetime
    requiere_revision: bool
    estado_analisis: EstadoAnalisis | None = None
    nivel_coincidencia: NivelCoincidencia | None = None
    cargo: str = ""
    cargo_traducido: dict[str, str] | None = None
    habilidades_detectadas: list[str] = field(default_factory=list)
    habilidades_detectadas_en: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class DetallePostulacion:
    """Lo que el reclutador revisa de una postulación (RF-15)."""

    postulacion: Postulacion
    cargo: str
    nombre_candidato: str
    correo_candidato: str
    telefono: str | None
    formacion: str | None
    experiencia: str | None
    certificaciones: str | None
    habilidades: list[str] = field(default_factory=list)
    requiere_revision: bool = False
    analisis: Analisis | None = None
    cargo_traducido: dict[str, str] | None = None


@dataclass(frozen=True)
class ResumenReclutador:
    """Conteos para el dashboard del reclutador (T23). Sin datos de candidatos."""

    vacantes_por_estado: dict[str, int]
    postulaciones_por_estado: dict[str, int]
    analisis_por_nivel: dict[str, int]
    analisis_pendientes: int
    analisis_con_error: int
    perfiles_en_revision: int
