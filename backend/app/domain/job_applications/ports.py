"""Puertos del módulo de postulaciones."""

from datetime import datetime
from typing import Protocol

from app.domain.job_applications.entities import (
    DetallePostulacion,
    EstadoPostulacion,
    Postulacion,
    PostulacionDelCandidato,
    PostulacionParaReclutador,
    ResumenReclutador,
)


class RepositorioPostulaciones(Protocol):
    def crear(self, candidato_id: int, vacante_id: int) -> Postulacion:
        """Lanza PostulacionDuplicada si ya existe (también ante dos peticiones a la vez)."""
        ...

    def obtener(self, postulacion_id: int) -> Postulacion | None: ...

    def listar_del_candidato(self, candidato_id: int) -> list[PostulacionDelCandidato]: ...

    def listar_de_vacante(
        self, vacante_id: int, estado: EstadoPostulacion | None = None
    ) -> list[PostulacionParaReclutador]: ...

    def cambiar_estado(self, postulacion_id: int, estado: EstadoPostulacion) -> None: ...

    def resumen_de_reclutador(self, reclutador_id: int) -> ResumenReclutador: ...

    def detalle(self, postulacion_id: int) -> DetallePostulacion | None:
        """Postulación con el perfil del candidato y su análisis."""
        ...

    def registrar_actividad(self, candidato_id: int, momento: datetime) -> None:
        """Actualiza fecha_ultima_actividad del candidato (postularse es actividad)."""
        ...

    def confirmar(self) -> None: ...
