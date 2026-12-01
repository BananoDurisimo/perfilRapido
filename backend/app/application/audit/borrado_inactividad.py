"""Borrado de candidatos inactivos (T18: RF-16, RN-09).

Se eliminan los candidatos cuya `fecha_ultima_actividad` (inicio de sesión, edición
del perfil o postulación) tiene más de 12 meses. Cada borrado queda en auditoría sin
datos personales. Lo ejecuta a diario un flujo programado de GitHub Actions (T01).
"""

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Protocol

from app.domain.audit.entities import Operacion, elemento
from app.domain.audit.ports import Auditor
from app.domain.users.ports import Reloj

logger = logging.getLogger("perfilrapido.auditoria")

# 12 meses de inactividad (Constitución 6). Se cuentan 365 días.
PERIODO_INACTIVIDAD = timedelta(days=365)


@dataclass(frozen=True)
class CandidatoInactivo:
    candidato_id: int
    usuario_id: int


class RepositorioInactivos(Protocol):
    def candidatos_inactivos(self, limite: datetime) -> list[CandidatoInactivo]:
        """Candidatos con fecha_ultima_actividad anterior al límite."""
        ...

    def eliminar_usuario(self, usuario_id: int) -> None:
        """Borra el usuario y, en cascada, todos sus datos de candidato."""
        ...

    def confirmar(self) -> None: ...


class ServicioBorradoInactividad:
    def __init__(self, repositorio: RepositorioInactivos, auditor: Auditor, reloj: Reloj) -> None:
        self._repo = repositorio
        self._auditor = auditor
        self._reloj = reloj

    def ejecutar(self) -> int:
        limite = self._reloj.ahora() - PERIODO_INACTIVIDAD
        inactivos = self._repo.candidatos_inactivos(limite)
        for candidato in inactivos:
            self._repo.eliminar_usuario(candidato.usuario_id)
            self._auditor.registrar(
                None,
                Operacion.ELIMINACION_POR_INACTIVIDAD,
                elemento("candidato", candidato.candidato_id),
            )
        self._repo.confirmar()
        logger.info("Borrado por inactividad: %s candidatos", len(inactivos))
        return len(inactivos)
