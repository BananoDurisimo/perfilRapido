"""Repositorio del perfil del candidato con SQLAlchemy (T12)."""

from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.domain.candidates.entities import DatosPerfil, Perfil
from app.infrastructure.database import models


class RepositorioCandidatosSQL:
    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def _fila(self, usuario_id: int) -> models.Candidato | None:
        return self._sesion.scalar(
            select(models.Candidato).where(models.Candidato.usuario_id == usuario_id)
        )

    def _a_entidad(self, fila: models.Candidato) -> Perfil:
        habilidades = self._sesion.scalars(
            select(models.Habilidad.nombre)
            .join(models.HabilidadCandidato)
            .where(models.HabilidadCandidato.candidato_id == fila.id)
            .order_by(models.HabilidadCandidato.id)
        ).all()
        return Perfil(
            candidato_id=fila.id,
            usuario_id=fila.usuario_id,
            datos=DatosPerfil(
                telefono=fila.telefono,
                formacion=fila.formacion,
                experiencia=fila.experiencia,
                certificaciones=fila.certificaciones,
                habilidades=list(habilidades),
            ),
            requiere_revision=fila.requiere_revision,
            fecha_carga_hoja_de_vida=fila.fecha_carga_hoja_de_vida,
            fecha_ultima_actividad=fila.fecha_ultima_actividad,
        )

    def obtener_perfil(self, usuario_id: int) -> Perfil | None:
        fila = self._fila(usuario_id)
        return self._a_entidad(fila) if fila else None

    def guardar_perfil(
        self,
        usuario_id: int,
        datos: DatosPerfil,
        requiere_revision: bool,
        fecha_carga: datetime | None,
        momento: datetime,
    ) -> Perfil:
        fila = self._fila(usuario_id)
        fila.telefono = datos.telefono
        fila.formacion = datos.formacion
        fila.experiencia = datos.experiencia
        fila.certificaciones = datos.certificaciones
        fila.requiere_revision = requiere_revision
        fila.fecha_ultima_actividad = momento
        if fecha_carga is not None:
            fila.fecha_carga_hoja_de_vida = fecha_carga

        self._sesion.execute(
            delete(models.HabilidadCandidato).where(
                models.HabilidadCandidato.candidato_id == fila.id
            )
        )
        for nombre in dict.fromkeys(datos.habilidades):
            self._sesion.add(
                models.HabilidadCandidato(candidato_id=fila.id, habilidad=self._habilidad(nombre))
            )
        self._sesion.flush()
        return self._a_entidad(fila)

    def eliminar_cuenta(self, usuario_id: int) -> None:
        # Las llaves foráneas borran en cascada perfil, autorización, habilidades,
        # tokens, postulaciones y análisis; la auditoría conserva el registro sin usuario.
        self._sesion.execute(delete(models.Usuario).where(models.Usuario.id == usuario_id))

    def habilidades_del_catalogo(self) -> list[str]:
        return list(self._sesion.scalars(select(models.Habilidad.nombre)))

    def confirmar(self) -> None:
        self._sesion.commit()

    def _habilidad(self, nombre: str) -> models.Habilidad:
        habilidad = self._sesion.scalar(
            select(models.Habilidad).where(models.Habilidad.nombre == nombre)
        )
        if habilidad is None:
            habilidad = models.Habilidad(nombre=nombre)
            self._sesion.add(habilidad)
            self._sesion.flush()
        return habilidad
