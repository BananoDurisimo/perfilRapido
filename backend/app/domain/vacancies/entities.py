"""Vacantes y sus reglas (T10: RF-06 y RF-07).

Estados (PROJECT_SPEC.md sección 12): borrador, publicada y cerrada.

- Se crea en borrador.
- Se publica desde borrador o cerrada (reabrir); se cierra solo si está publicada.
- Se modifica mientras no esté cerrada.
- Solo se elimina en borrador: una vacante que ya se publicó se cierra, para no perder
  las postulaciones que recibió.
- Los candidatos solo ven las vacantes publicadas.
"""

import enum
from dataclasses import dataclass, field
from datetime import datetime


class EstadoVacante(enum.StrEnum):
    BORRADOR = "borrador"
    PUBLICADA = "publicada"
    CERRADA = "cerrada"


class TipoContrato(enum.StrEnum):
    TERMINO_INDEFINIDO = "termino_indefinido"
    TERMINO_FIJO = "termino_fijo"
    OBRA_O_LABOR = "obra_o_labor"
    PRESTACION_DE_SERVICIOS = "prestacion_de_servicios"
    APRENDIZAJE = "aprendizaje"


class Jornada(enum.StrEnum):
    TIEMPO_COMPLETO = "tiempo_completo"
    MEDIO_TIEMPO = "medio_tiempo"
    POR_HORAS = "por_horas"


class Modalidad(enum.StrEnum):
    PRESENCIAL = "presencial"
    HIBRIDO = "hibrido"
    REMOTO = "remoto"


# Vacantes que se muestran en la página de inicio, sin sesión (RF-07).
MAXIMO_DESTACADAS = 5


@dataclass(frozen=True)
class Requisito:
    habilidad: str
    nivel: str | None = None


@dataclass(frozen=True)
class DatosVacante:
    cargo: str
    descripcion: str
    formacion_requerida: str | None = None
    experiencia_requerida: str | None = None
    requisitos: list[Requisito] = field(default_factory=list)
    salario: str | None = None
    tipo_contrato: TipoContrato | None = None
    jornada: Jornada | None = None
    modalidad: Modalidad | None = None


# Idiomas de la interfaz (RNF-03).
IDIOMAS = ("es", "en")


@dataclass(frozen=True)
class TextosVacante:
    """Los textos de una oferta en un idioma."""

    cargo: str
    descripcion: str
    formacion_requerida: str | None = None
    experiencia_requerida: str | None = None
    salario: str | None = None
    requisitos: list[Requisito] = field(default_factory=list)


@dataclass
class Vacante:
    id: int
    reclutador_id: int
    cargo: str
    descripcion: str
    formacion_requerida: str | None
    experiencia_requerida: str | None
    estado: EstadoVacante
    fecha_creacion: datetime
    requisitos: list[Requisito] = field(default_factory=list)
    salario: str | None = None
    tipo_contrato: TipoContrato | None = None
    jornada: Jornada | None = None
    modalidad: Modalidad | None = None
    traducciones: dict[str, TextosVacante] | None = None

    @property
    def textos(self) -> TextosVacante:
        """Los textos tal como los escribió el reclutador."""
        return TextosVacante(
            cargo=self.cargo,
            descripcion=self.descripcion,
            formacion_requerida=self.formacion_requerida,
            experiencia_requerida=self.experiencia_requerida,
            salario=self.salario,
            requisitos=list(self.requisitos),
        )

    def puede_publicarse(self) -> bool:
        return self.estado in (EstadoVacante.BORRADOR, EstadoVacante.CERRADA)

    def puede_cerrarse(self) -> bool:
        return self.estado == EstadoVacante.PUBLICADA

    def puede_modificarse(self) -> bool:
        return self.estado != EstadoVacante.CERRADA

    def puede_eliminarse(self) -> bool:
        return self.estado == EstadoVacante.BORRADOR

    def visible_para_candidatos(self) -> bool:
        return self.estado == EstadoVacante.PUBLICADA


def normalizar_habilidad(nombre: str) -> str:
    """Las habilidades se guardan una sola vez, sin mayúsculas ni espacios extra."""
    return " ".join(nombre.split()).lower()


def normalizar_requisitos(requisitos: list[Requisito]) -> list[Requisito]:
    """Quita vacíos y repetidos (gana el último nivel indicado para cada habilidad)."""
    unicos: dict[str, Requisito] = {}
    for requisito in requisitos:
        nombre = normalizar_habilidad(requisito.habilidad)
        if nombre:
            nivel = requisito.nivel.strip() if requisito.nivel else None
            unicos[nombre] = Requisito(nombre, nivel or None)
    return list(unicos.values())
