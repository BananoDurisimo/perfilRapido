"""Repositorio de postulaciones con SQLAlchemy (T15)."""

from datetime import datetime

from sqlalchemy import Select, func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.domain.job_applications.entities import (
    MAXIMO_POR_PAGINA,
    DetallePostulacion,
    Encuentro,
    EstadoPostulacion,
    Postulacion,
    PostulacionDelCandidato,
    PostulacionParaReclutador,
    ResumenReclutador,
)
from app.domain.job_applications.errors import PostulacionDuplicada
from app.infrastructure.database import models
from app.infrastructure.database.repositorio_analisis import a_entidad as a_analisis
from app.infrastructure.database.repositorio_vacantes import cargo_por_idioma


def _citacion(fila: models.Postulacion) -> Encuentro | None:
    if fila.estado != EstadoPostulacion.SELECCIONADA or fila.citacion_fecha is None:
        return None
    return Encuentro(
        fila.citacion_direccion or "",
        fila.citacion_fecha,
        fila.citacion_hora,
        fila.citacion_telefono or "",
    )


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

    def obtener(self, postulacion_id: int, bloquear: bool = False) -> Postulacion | None:
        # Con bloquear, la fila queda reservada hasta confirmar: un segundo cambio de estado
        # simultáneo espera y ve el estado nuevo (no se envía el correo dos veces).
        fila = self._sesion.get(
            models.Postulacion, postulacion_id, with_for_update=bloquear, populate_existing=True
        )
        return _a_entidad(fila) if fila else None

    def listar_del_candidato(self, candidato_id: int) -> list[PostulacionDelCandidato]:
        filas = self._sesion.execute(
            select(models.Postulacion, models.Vacante.cargo, models.Vacante.traducciones)
            .join(models.Vacante, models.Vacante.id == models.Postulacion.vacante_id)
            .where(models.Postulacion.candidato_id == candidato_id)
            .order_by(models.Postulacion.fecha.desc(), models.Postulacion.id.desc())
        ).all()
        return [
            PostulacionDelCandidato(
                p.id,
                p.vacante_id,
                cargo,
                p.estado,
                p.fecha,
                novedad=not p.cambio_visto,
                fecha_cambio_estado=p.fecha_cambio_estado,
                cargo_traducido=cargo_por_idioma(traducciones),
                citacion=_citacion(p),
            )
            for p, cargo, traducciones in filas
        ]

    def contar_novedades(self, candidato_id: int) -> int:
        return (
            self._sesion.scalar(
                select(func.count())
                .select_from(models.Postulacion)
                .where(
                    models.Postulacion.candidato_id == candidato_id,
                    models.Postulacion.cambio_visto.is_(False),
                )
            )
            or 0
        )

    def marcar_novedades_vistas(self, candidato_id: int, ids: list[int]) -> None:
        self._sesion.execute(
            update(models.Postulacion)
            .where(
                models.Postulacion.candidato_id == candidato_id,
                models.Postulacion.id.in_(ids),
            )
            .values(cambio_visto=True)
        )

    def listar_de_vacante(
        self,
        vacante_id: int,
        estado: EstadoPostulacion | None = None,
        limite: int = MAXIMO_POR_PAGINA,
        desplazamiento: int = 0,
    ) -> list[PostulacionParaReclutador]:
        consulta = (
            self._consulta_para_reclutador()
            .where(models.Postulacion.vacante_id == vacante_id)
            .order_by(models.Postulacion.fecha.asc(), models.Postulacion.id.asc())
            .limit(limite)
            .offset(desplazamiento)
        )
        if estado is not None:
            consulta = consulta.where(models.Postulacion.estado == estado)
        return self._filas_para_reclutador(consulta)

    def listar_de_reclutador(
        self, reclutador_id: int, limite: int = MAXIMO_POR_PAGINA, desplazamiento: int = 0
    ) -> list[PostulacionParaReclutador]:
        return self._filas_para_reclutador(
            self._consulta_para_reclutador()
            .where(models.Vacante.reclutador_id == reclutador_id)
            .order_by(models.Postulacion.fecha.desc(), models.Postulacion.id.desc())
            .limit(limite)
            .offset(desplazamiento)
        )

    @staticmethod
    def _consulta_para_reclutador() -> Select:
        return (
            select(
                models.Postulacion,
                models.Usuario.nombre,
                models.Candidato.requiere_revision,
                models.Analisis,
                models.Vacante.cargo,
                models.Vacante.traducciones,
            )
            .join(models.Candidato, models.Candidato.id == models.Postulacion.candidato_id)
            .join(models.Usuario, models.Usuario.id == models.Candidato.usuario_id)
            .join(models.Vacante, models.Vacante.id == models.Postulacion.vacante_id)
            .outerjoin(models.Analisis, models.Analisis.postulacion_id == models.Postulacion.id)
        )

    def _filas_para_reclutador(self, consulta: Select) -> list[PostulacionParaReclutador]:
        filas = self._sesion.execute(consulta.execution_options(populate_existing=True)).all()
        lista = []
        for p, nombre, revision, analisis, cargo, traducciones in filas:
            resultado = a_analisis(analisis).resultado if analisis else None
            ingles = resultado.traduccion_en if resultado else None
            lista.append(
                PostulacionParaReclutador(
                    id=p.id,
                    vacante_id=p.vacante_id,
                    candidato_id=p.candidato_id,
                    nombre_candidato=nombre,
                    estado=p.estado,
                    fecha=p.fecha,
                    requiere_revision=revision,
                    estado_analisis=analisis.estado if analisis else None,
                    nivel_coincidencia=analisis.nivel_coincidencia if analisis else None,
                    cargo=cargo,
                    cargo_traducido=cargo_por_idioma(traducciones),
                    habilidades_detectadas=resultado.habilidades_detectadas if resultado else [],
                    habilidades_detectadas_en=ingles.habilidades_detectadas if ingles else [],
                )
            )
        return lista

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
        # Al cambiar el estado de la postulación el perfil ya se revisó.
        en_revision = self._sesion.scalar(
            select(func.count(func.distinct(models.Candidato.id)))
            .join(models.Postulacion, models.Postulacion.candidato_id == models.Candidato.id)
            .where(
                models.Postulacion.vacante_id.in_(de_sus_vacantes),
                models.Candidato.requiere_revision.is_(True),
                models.Postulacion.estado == EstadoPostulacion.RECIBIDA,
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
            select(models.Postulacion, models.Candidato, models.Usuario, models.Vacante)
            .join(models.Candidato, models.Candidato.id == models.Postulacion.candidato_id)
            .join(models.Usuario, models.Usuario.id == models.Candidato.usuario_id)
            .join(models.Vacante, models.Vacante.id == models.Postulacion.vacante_id)
            .where(models.Postulacion.id == postulacion_id)
        ).one_or_none()
        if fila is None:
            return None
        postulacion, candidato, usuario, vacante = fila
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
            analisis = a_analisis(analisis_fila)
        return DetallePostulacion(
            postulacion=_a_entidad(postulacion),
            cargo=vacante.cargo,
            nombre_candidato=usuario.nombre,
            correo_candidato=usuario.correo,
            telefono=candidato.telefono,
            formacion=candidato.formacion,
            experiencia=candidato.experiencia,
            certificaciones=candidato.certificaciones,
            habilidades=list(habilidades),
            requiere_revision=candidato.requiere_revision,
            analisis=analisis,
            cargo_traducido=cargo_por_idioma(vacante.traducciones),
        )

    def cambiar_estado(
        self,
        postulacion_id: int,
        estado: EstadoPostulacion,
        momento: datetime,
        citacion: Encuentro | None = None,
    ) -> None:
        self._sesion.execute(
            update(models.Postulacion)
            .where(models.Postulacion.id == postulacion_id)
            .values(
                estado=estado,
                cambio_visto=False,
                fecha_cambio_estado=momento,
                citacion_direccion=citacion.direccion if citacion else None,
                citacion_fecha=citacion.fecha if citacion else None,
                citacion_hora=citacion.hora if citacion else None,
                citacion_telefono=citacion.telefono if citacion else None,
            )
        )

    def registrar_actividad(self, candidato_id: int, momento: datetime) -> None:
        self._sesion.execute(
            update(models.Candidato)
            .where(models.Candidato.id == candidato_id)
            .values(fecha_ultima_actividad=momento)
        )

    def confirmar(self) -> None:
        self._sesion.commit()
