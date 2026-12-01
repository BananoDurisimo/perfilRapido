"""Auditoría con SQLAlchemy (T13 y T18)."""

from datetime import datetime

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.application.audit.borrado_inactividad import CandidatoInactivo
from app.application.audit.consulta import FiltroAuditoria
from app.domain.audit.entities import Operacion, RegistroAuditoria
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


class RepositorioAuditoriaSQL:
    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    # --- Consulta (RF-17) ---
    def buscar(self, filtro: FiltroAuditoria) -> tuple[list[RegistroAuditoria], int]:
        condiciones = []
        if filtro.operacion:
            condiciones.append(models.Auditoria.operacion == filtro.operacion)
        if filtro.elemento:
            condiciones.append(models.Auditoria.elemento_afectado == filtro.elemento)
        if filtro.usuario_id is not None:
            condiciones.append(models.Auditoria.usuario_id == filtro.usuario_id)
        if filtro.desde:
            condiciones.append(models.Auditoria.fecha >= filtro.desde)
        if filtro.hasta:
            condiciones.append(models.Auditoria.fecha <= filtro.hasta)

        total = self._sesion.scalar(
            select(func.count()).select_from(models.Auditoria).where(*condiciones)
        )
        filas = self._sesion.scalars(
            select(models.Auditoria)
            .where(*condiciones)
            .order_by(models.Auditoria.fecha.desc(), models.Auditoria.id.desc())
            .limit(filtro.limite)
            .offset(filtro.desplazamiento)
        )
        registros = [
            RegistroAuditoria(f.id, f.usuario_id, f.operacion, f.fecha, f.elemento_afectado)
            for f in filas
        ]
        return registros, total or 0

    # --- Borrado por inactividad (RF-16) ---
    def candidatos_inactivos(self, limite: datetime) -> list[CandidatoInactivo]:
        filas = self._sesion.execute(
            select(models.Candidato.id, models.Candidato.usuario_id)
            .where(models.Candidato.fecha_ultima_actividad < limite)
            .order_by(models.Candidato.id)
        ).all()
        return [CandidatoInactivo(candidato_id, usuario_id) for candidato_id, usuario_id in filas]

    def eliminar_usuario(self, usuario_id: int) -> None:
        self._sesion.execute(delete(models.Usuario).where(models.Usuario.id == usuario_id))

    def confirmar(self) -> None:
        self._sesion.commit()
