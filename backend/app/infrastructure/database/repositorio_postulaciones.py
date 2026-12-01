"""Repositorio de postulaciones con SQLAlchemy (T15)."""

from datetime import datetime

from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.domain.analysis.entities import Analisis, ResultadoAnalisis
from app.domain.job_applications.entities import (
    DetallePostulacion,
    EstadoPostulacion,
    Postulacion,
    PostulacionDelCandidato,
    PostulacionParaReclutador,
    ResumenReclutador,
)
from app.domain.job_applications.errors import PostulacionDuplicada
from app.infrastructure.database import models


def _a_entidad(fila: models.Postulacion) -> Postulacion:
    return Postulacion(fila.id, fila.candidato_id, fila.vacante_id, fila.estado, fila.fecha)


class RepositorioPostulacionesSQL:
    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def crear(self, candidato_id: int, vacante_id: int) -> Postulacion:
        fila = models.Postulacion(
            candidato_id=candidato_id, vacante_id=vacante_id, estado=EstadoPostulacion.RECIBIDA
        )
        self._sesion.add(fila)
        try:
            self._sesion.flush()
        except IntegrityError as exc:
            # La restricción única también cubre dos postulaciones simultáneas (CP-09).
            self._sesion.rollback()
            raise PostulacionDuplicada() from exc
        self._sesion.refresh(fila)
        return _a_entidad(fila)

    def obtener(self, postulacion_id: int) -> Postulacion | None:
        fila = self._sesion.get(models.Postulacion, postulacion_id)
        if fila is not None:
            self._sesion.refresh(fila)
        return _a_entidad(fila) if fila else None

    def listar_del_candidato(self, candidato_id: int) -> list[PostulacionDelCandidato]:
        filas = self._sesion.execute(
            select(models.Postulacion, models.Vacante.cargo)
            .join(models.Vacante, models.Vacante.id == models.Postulacion.vacante_id)
            .where(models.Postulacion.candidato_id == candidato_id)
            .order_by(models.Postulacion.fecha.desc(), models.Postulacion.id.desc())
        ).all()
        return [
            PostulacionDelCandidato(p.id, p.vacante_id, cargo, p.estado, p.fecha)
            for p, cargo in filas
        ]

    def listar_de_vacante(
        self, vacante_id: int, estado: EstadoPostulacion | None = None
    ) -> list[PostulacionParaReclutador]:
        consulta = (
            select(
                models.Postulacion,
                models.Usuario.nombre,
                models.Candidato.requiere_revision,
                models.Analisis.estado,
                models.Analisis.nivel_coincidencia,
            )
            .join(models.Candidato, models.Candidato.id == models.Postulacion.candidato_id)
            .join(models.Usuario, models.Usuario.id == models.Candidato.usuario_id)
            .outerjoin(models.Analisis, models.Analisis.postulacion_id == models.Postulacion.id)
            .where(models.Postulacion.vacante_id == vacante_id)
            .order_by(models.Postulacion.fecha.asc(), models.Postulacion.id.asc())
        )
        if estado is not None:
            consulta = consulta.where(models.Postulacion.estado == estado)
        return [
            PostulacionParaReclutador(
                p.id,
                p.vacante_id,
                p.candidato_id,
                nombre,
                p.estado,
                p.fecha,
                revision,
                estado_analisis,
                nivel,
            )
            for p, nombre, revision, estado_analisis, nivel in self._sesion.execute(consulta).all()
        ]

    def resumen_de_reclutador(self, reclutador_id: int) -> ResumenReclutador:
        de_sus_vacantes = select(models.Vacante.id).where(
            models.Vacante.reclutador_id == reclutador_id
        )

        def contar(columna, *condiciones, desde=models.Postulacion) -> dict[str, int]:
            filas = self._sesion.execute(
                select(columna, func.count())
                .select_from(desde)
                .where(*condiciones)
                .group_by(columna)
            ).all()
            return {str(clave.value if hasattr(clave, "value") else clave): n for clave, n in filas}

        vacantes = contar(
            models.Vacante.estado,
            models.Vacante.reclutador_id == reclutador_id,
            desde=models.Vacante,
        )
        postulaciones = contar(
            models.Postulacion.estado, models.Postulacion.vacante_id.in_(de_sus_vacantes)
        )
        con_analisis = (
            select(models.Analisis.estado, models.Analisis.nivel_coincidencia)
            .join(models.Postulacion, models.Postulacion.id == models.Analisis.postulacion_id)
            .where(models.Postulacion.vacante_id.in_(de_sus_vacantes))
        )
        niveles: dict[str, int] = {}
        pendientes = errores = 0
        for estado, nivel in self._sesion.execute(con_analisis).all():
            if nivel is not None and estado == "completado":
                niveles[nivel.value] = niveles.get(nivel.value, 0) + 1
            elif estado in ("pendiente", "en_procesamiento"):
                pendientes += 1
            elif estado == "error":
                errores += 1
        en_revision = self._sesion.scalar(
            select(func.count(func.distinct(models.Candidato.id)))
            .join(models.Postulacion, models.Postulacion.candidato_id == models.Candidato.id)
            .where(
                models.Postulacion.vacante_id.in_(de_sus_vacantes),
                models.Candidato.requiere_revision.is_(True),
            )
        )
        return ResumenReclutador(
            vacantes_por_estado=vacantes,
            postulaciones_por_estado=postulaciones,
            analisis_por_nivel=niveles,
            analisis_pendientes=pendientes,
            analisis_con_error=errores,
            perfiles_en_revision=en_revision or 0,
        )

    def detalle(self, postulacion_id: int) -> DetallePostulacion | None:
        fila = self._sesion.execute(
            select(models.Postulacion, models.Candidato, models.Usuario, models.Vacante.cargo)
            .join(models.Candidato, models.Candidato.id == models.Postulacion.candidato_id)
            .join(models.Usuario, models.Usuario.id == models.Candidato.usuario_id)
            .join(models.Vacante, models.Vacante.id == models.Postulacion.vacante_id)
            .where(models.Postulacion.id == postulacion_id)
        ).one_or_none()
        if fila is None:
            return None
        postulacion, candidato, usuario, cargo = fila
        self._sesion.refresh(postulacion)
        habilidades = self._sesion.scalars(
            select(models.Habilidad.nombre)
            .join(models.HabilidadCandidato)
            .where(models.HabilidadCandidato.candidato_id == candidato.id)
            .order_by(models.HabilidadCandidato.id)
        ).all()
        analisis_fila = self._sesion.scalar(
            select(models.Analisis).where(models.Analisis.postulacion_id == postulacion_id)
        )
        analisis = None
        if analisis_fila is not None:
            self._sesion.refresh(analisis_fila)
            resultado = None
            if analisis_fila.nivel_coincidencia is not None:
                resultado = ResultadoAnalisis(
                    resumen=analisis_fila.resumen or "",
                    habilidades_detectadas=list(analisis_fila.habilidades_detectadas or []),
                    nivel_coincidencia=analisis_fila.nivel_coincidencia,
                    explicacion=analisis_fila.explicacion or "",
                )
            analisis = Analisis(
                analisis_fila.id,
                postulacion_id,
                analisis_fila.estado,
                analisis_fila.fecha_actualizacion,
                resultado,
            )
        return DetallePostulacion(
            postulacion=_a_entidad(postulacion),
            cargo=cargo,
            nombre_candidato=usuario.nombre,
            correo_candidato=usuario.correo,
            telefono=candidato.telefono,
            formacion=candidato.formacion,
            experiencia=candidato.experiencia,
            certificaciones=candidato.certificaciones,
            habilidades=list(habilidades),
            requiere_revision=candidato.requiere_revision,
            analisis=analisis,
        )

    def cambiar_estado(self, postulacion_id: int, estado: EstadoPostulacion) -> None:
        self._sesion.execute(
            update(models.Postulacion)
            .where(models.Postulacion.id == postulacion_id)
            .values(estado=estado)
        )

    def registrar_actividad(self, candidato_id: int, momento: datetime) -> None:
        self._sesion.execute(
            update(models.Candidato)
            .where(models.Candidato.id == candidato_id)
            .values(fecha_ultima_actividad=momento)
        )

    def confirmar(self) -> None:
        self._sesion.commit()
