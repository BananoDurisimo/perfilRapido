"""Repositorio de análisis con SQLAlchemy (T16)."""

from datetime import UTC, datetime

from sqlalchemy import and_, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.domain.analysis.entities import (
    PLAZO_PROCESAMIENTO,
    Analisis,
    DatosParaAnalisis,
    EstadoAnalisis,
    ResultadoAnalisis,
    TraduccionAnalisis,
    VacanteParaAnalisis,
)
from app.infrastructure.database import models


def _traduccion_a_json(traduccion: TraduccionAnalisis | None) -> dict | None:
    if traduccion is None:
        return None
    return {
        "resumen": traduccion.resumen,
        "habilidades_detectadas": traduccion.habilidades_detectadas,
        "explicacion": traduccion.explicacion,
    }


def _es_reintentable():
    """La misma regla que Analisis.reintentable, como condición SQL."""
    return or_(
        models.Analisis.estado.in_([EstadoAnalisis.PENDIENTE, EstadoAnalisis.ERROR]),
        and_(
            models.Analisis.estado == EstadoAnalisis.EN_PROCESAMIENTO,
            models.Analisis.fecha_actualizacion < datetime.now(UTC) - PLAZO_PROCESAMIENTO,
        ),
    )


def a_entidad(fila: models.Analisis) -> Analisis:
    resultado = None
    if fila.estado == EstadoAnalisis.COMPLETADO and fila.nivel_coincidencia is not None:
        en = fila.traduccion_en
        resultado = ResultadoAnalisis(
            resumen=fila.resumen or "",
            habilidades_detectadas=list(fila.habilidades_detectadas or []),
            nivel_coincidencia=fila.nivel_coincidencia,
            explicacion=fila.explicacion or "",
            traduccion_en=(
                TraduccionAnalisis(
                    en["resumen"], list(en["habilidades_detectadas"]), en["explicacion"]
                )
                if en
                else None
            ),
        )
    return Analisis(fila.id, fila.postulacion_id, fila.estado, fila.fecha_actualizacion, resultado)


class RepositorioAnalisisSQL:
    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def _fila(self, postulacion_id: int) -> models.Analisis | None:
        return self._sesion.scalar(
            select(models.Analisis).where(models.Analisis.postulacion_id == postulacion_id)
        )

    def obtener_o_crear(self, postulacion_id: int) -> Analisis:
        fila = self._fila(postulacion_id)
        if fila is None:
            fila = models.Analisis(postulacion_id=postulacion_id, estado=EstadoAnalisis.PENDIENTE)
            self._sesion.add(fila)
            try:
                self._sesion.flush()
            except IntegrityError:
                # Otro proceso lo creó al mismo tiempo (restricción única por postulación).
                self._sesion.rollback()
                fila = self._fila(postulacion_id)
            else:
                self._sesion.refresh(fila)
        return a_entidad(fila)

    def obtener(self, postulacion_id: int) -> Analisis | None:
        fila = self._fila(postulacion_id)
        if fila is not None:
            self._sesion.refresh(fila)
        return a_entidad(fila) if fila else None

    def datos_para_analisis(self, postulacion_id: int) -> DatosParaAnalisis | None:
        fila = self._sesion.execute(
            select(models.Postulacion, models.Candidato, models.Usuario.nombre, models.Vacante)
            .join(models.Candidato, models.Candidato.id == models.Postulacion.candidato_id)
            .join(models.Usuario, models.Usuario.id == models.Candidato.usuario_id)
            .join(models.Vacante, models.Vacante.id == models.Postulacion.vacante_id)
            .where(models.Postulacion.id == postulacion_id)
        ).one_or_none()
        if fila is None:
            return None
        _, candidato, nombre, vacante = fila
        habilidades = self._sesion.scalars(
            select(models.Habilidad.nombre)
            .join(models.HabilidadCandidato)
            .where(models.HabilidadCandidato.candidato_id == candidato.id)
            .order_by(models.HabilidadCandidato.id)
        ).all()
        return DatosParaAnalisis(
            nombre_candidato=nombre,
            formacion=candidato.formacion,
            experiencia=candidato.experiencia,
            certificaciones=candidato.certificaciones,
            habilidades=list(habilidades),
            vacante=VacanteParaAnalisis(
                cargo=vacante.cargo,
                descripcion=vacante.descripcion,
                formacion_requerida=vacante.formacion_requerida,
                experiencia_requerida=vacante.experiencia_requerida,
                habilidades_requeridas=[r.habilidad.nombre for r in vacante.requisitos],
            ),
        )

    def cambiar_estado(self, postulacion_id: int, estado: EstadoAnalisis) -> None:
        self._sesion.execute(
            update(models.Analisis)
            .where(models.Analisis.postulacion_id == postulacion_id)
            .values(estado=estado)
        )

    def tomar(self, postulacion_id: int) -> bool:
        resultado = self._sesion.execute(
            update(models.Analisis)
            .where(models.Analisis.postulacion_id == postulacion_id, _es_reintentable())
            .values(estado=EstadoAnalisis.EN_PROCESAMIENTO)
        )
        return resultado.rowcount == 1

    def guardar_resultado(self, postulacion_id: int, resultado: ResultadoAnalisis) -> None:
        self._sesion.execute(
            update(models.Analisis)
            .where(models.Analisis.postulacion_id == postulacion_id)
            .values(
                estado=EstadoAnalisis.COMPLETADO,
                resumen=resultado.resumen,
                habilidades_detectadas=resultado.habilidades_detectadas,
                nivel_coincidencia=resultado.nivel_coincidencia,
                explicacion=resultado.explicacion,
                traduccion_en=_traduccion_a_json(resultado.traduccion_en),
            )
        )

    def guardar_traduccion(self, postulacion_id: int, traduccion: TraduccionAnalisis) -> None:
        self._sesion.execute(
            update(models.Analisis)
            .where(models.Analisis.postulacion_id == postulacion_id)
            # Traducir no cambia el análisis: se conserva su fecha.
            .values(
                traduccion_en=_traduccion_a_json(traduccion),
                fecha_actualizacion=models.Analisis.fecha_actualizacion,
            )
        )

    def pendientes_o_con_error(self) -> list[int]:
        return list(
            self._sesion.scalars(
                select(models.Analisis.postulacion_id)
                .where(_es_reintentable())
                .order_by(models.Analisis.id)
            )
        )

    def confirmar(self) -> None:
        self._sesion.commit()
