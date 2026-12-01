"""Registro de auditoría con SQLAlchemy (T13; se amplía en T18)."""

from sqlalchemy.orm import Session

from app.domain.audit.entities import Operacion
from app.infrastructure.database import models


class AuditorSQL:
    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def registrar(self, usuario_id: int | None, operacion: Operacion, elemento: str) -> None:
        self._sesion.add(
            models.Auditoria(
                usuario_id=usuario_id, operacion=operacion.value, elemento_afectado=elemento
            )
        )
