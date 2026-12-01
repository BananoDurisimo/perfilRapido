"""Consulta de la auditoría por el administrador (T18: RF-17)."""

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from app.domain.audit.entities import RegistroAuditoria


@dataclass(frozen=True)
class FiltroAuditoria:
    operacion: str | None = None
    elemento: str | None = None
    usuario_id: int | None = None
    desde: datetime | None = None
    hasta: datetime | None = None
    limite: int = 100
    desplazamiento: int = 0


class RepositorioConsultaAuditoria(Protocol):
    def buscar(self, filtro: FiltroAuditoria) -> tuple[list[RegistroAuditoria], int]:
        """Registros más recientes primero y el total que cumple el filtro."""
        ...


class ServicioConsultaAuditoria:
    def __init__(self, repositorio: RepositorioConsultaAuditoria) -> None:
        self._repo = repositorio

    def buscar(self, filtro: FiltroAuditoria) -> tuple[list[RegistroAuditoria], int]:
        return self._repo.buscar(filtro)
