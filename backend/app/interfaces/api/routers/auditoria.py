"""Consulta de la auditoría (T18: RF-17). Solo para el administrador."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from app.application.audit.consulta import FiltroAuditoria, ServicioConsultaAuditoria
from app.domain.audit.entities import Operacion
from app.domain.users.entities import NombreRol, Usuario
from app.interfaces.api.dependencies import obtener_servicio_consulta_auditoria
from app.interfaces.api.seguridad import requerir_rol

router = APIRouter(prefix="/admin/auditoria", tags=["Auditoría"])

Administrador = Annotated[Usuario, Depends(requerir_rol(NombreRol.ADMINISTRADOR))]
Servicio = Annotated[ServicioConsultaAuditoria, Depends(obtener_servicio_consulta_auditoria)]


class RegistroSalida(BaseModel):
    id: int
    usuario_id: int | None
    operacion: str
    fecha: datetime
    elemento_afectado: str


class PaginaAuditoria(BaseModel):
    total: int
    registros: list[RegistroSalida]


@router.get("", response_model=PaginaAuditoria)
def consultar_auditoria(
    _: Administrador,
    servicio: Servicio,
    operacion: Operacion | None = None,
    elemento: Annotated[str | None, Query(max_length=100, examples=["candidato:12"])] = None,
    usuario_id: int | None = None,
    desde: datetime | None = None,
    hasta: datetime | None = None,
    limite: Annotated[int, Query(ge=1, le=500)] = 100,
    desplazamiento: Annotated[int, Query(ge=0)] = 0,
) -> PaginaAuditoria:
    registros, total = servicio.buscar(
        FiltroAuditoria(
            operacion=operacion.value if operacion else None,
            elemento=elemento,
            usuario_id=usuario_id,
            desde=desde,
            hasta=hasta,
            limite=limite,
            desplazamiento=desplazamiento,
        )
    )
    return PaginaAuditoria(
        total=total,
        registros=[
            RegistroSalida(
                id=r.id,
                usuario_id=r.usuario_id,
                operacion=r.operacion,
                fecha=r.fecha,
                elemento_afectado=r.elemento_afectado,
            )
            for r in registros
        ],
    )
