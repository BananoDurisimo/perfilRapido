"""Puertos de la auditoría."""

from typing import Protocol

from app.domain.audit.entities import Operacion


class Auditor(Protocol):
    def registrar(self, usuario_id: int | None, operacion: Operacion, elemento: str) -> None:
        """Agrega el registro a la transacción en curso (se guarda al confirmar)."""
        ...
