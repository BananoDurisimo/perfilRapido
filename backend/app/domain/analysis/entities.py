"""Análisis de la postulación (T16: RF-13 y RF-14).

El análisis es solo un apoyo para el reclutador: resume el perfil, detecta
habilidades y clasifica la coincidencia como alta, media o baja con su explicación.
Nunca descarta ni selecciona candidatos (Constitución 5.3).
"""

import enum
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta

# Un análisis "en procesamiento" que no termina en este plazo se da por perdido (por
# ejemplo, el servidor se reinició a mitad) y se puede volver a ejecutar.
PLAZO_PROCESAMIENTO = timedelta(minutes=10)


class EstadoAnalisis(enum.StrEnum):
    PENDIENTE = "pendiente"
    EN_PROCESAMIENTO = "en_procesamiento"
    COMPLETADO = "completado"
    ERROR = "error"


class NivelCoincidencia(enum.StrEnum):
    ALTO = "alto"
    MEDIO = "medio"
    BAJO = "bajo"


@dataclass(frozen=True)
class TraduccionAnalisis:
    """Los textos del análisis en inglés. El nivel es el mismo en los dos idiomas."""

    resumen: str
    habilidades_detectadas: list[str]
    explicacion: str


@dataclass(frozen=True)
class ResultadoAnalisis:
    resumen: str
    habilidades_detectadas: list[str]
    nivel_coincidencia: NivelCoincidencia
    explicacion: str
    traduccion_en: TraduccionAnalisis | None = None


@dataclass(frozen=True)
class Analisis:
    id: int
    postulacion_id: int
    estado: EstadoAnalisis
    fecha_actualizacion: datetime
    resultado: ResultadoAnalisis | None = None

    @property
    def reintentable(self) -> bool:
        if self.estado == EstadoAnalisis.EN_PROCESAMIENTO:
            return datetime.now(UTC) - self.fecha_actualizacion > PLAZO_PROCESAMIENTO
        return self.estado in (EstadoAnalisis.PENDIENTE, EstadoAnalisis.ERROR)


@dataclass(frozen=True)
class VacanteParaAnalisis:
    cargo: str
    descripcion: str
    formacion_requerida: str | None
    experiencia_requerida: str | None
    habilidades_requeridas: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class DatosParaAnalisis:
    """Lo que se necesita para analizar una postulación (antes de anonimizar)."""

    nombre_candidato: str
    formacion: str | None
    experiencia: str | None
    certificaciones: str | None
    habilidades: list[str]
    vacante: VacanteParaAnalisis
