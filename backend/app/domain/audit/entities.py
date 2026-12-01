"""Auditoría de operaciones sobre datos de candidatos (Constitución 6, RF-17).

Cada registro guarda quién (usuario_id), qué operación, cuándo y sobre qué
elemento ("candidato:12", "postulacion:40"), sin datos personales en el detalle.
"""

import enum
from dataclasses import dataclass
from datetime import datetime


class Operacion(enum.StrEnum):
    CONSULTA = "consulta"
    CREACION = "creacion"
    MODIFICACION = "modificacion"
    ELIMINACION = "eliminacion"
    ELIMINACION_POR_INACTIVIDAD = "eliminacion_por_inactividad"


@dataclass(frozen=True)
class RegistroAuditoria:
    id: int
    usuario_id: int | None
    operacion: str
    fecha: datetime
    elemento_afectado: str


def elemento(tipo: str, identificador: int) -> str:
    return f"{tipo}:{identificador}"
