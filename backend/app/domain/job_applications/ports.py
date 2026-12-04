"""Puertos del módulo de postulaciones."""

from datetime import datetime
from typing import Protocol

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


class NotificadorDecision(Protocol):
    """Correos de la decisión del reclutador. Lanza ErrorServicioCorreo si falla el servicio.

    Solo recibe nombre, correo, cargo y datos del encuentro (Constitución 6).
    """

    def enviar_no_seleccionado(self, nombre: str, correo: str, cargo: str, enlace: str) -> None: ...

    def enviar_seleccionado(
        self, nombre: str, correo: str, cargo: str, encuentro: Encuentro, enlace: str
    ) -> None: ...


class RepositorioPostulaciones(Protocol):
    def crear(self, candidato_id: int, vacante_id: int) -> Postulacion:
        """Lanza PostulacionDuplicada si ya existe (también ante dos peticiones a la vez)."""
        ...

    def obtener(self, postulacion_id: int, bloquear: bool = False) -> Postulacion | None:
        """Con bloquear=True la fila queda reservada hasta confirmar la transacción."""
        ...

    def listar_del_candidato(self, candidato_id: int) -> list[PostulacionDelCandidato]: ...

    def listar_de_vacante(
        self,
        vacante_id: int,
        estado: EstadoPostulacion | None = None,
        limite: int = MAXIMO_POR_PAGINA,
        desplazamiento: int = 0,
    ) -> list[PostulacionParaReclutador]: ...

    def listar_de_reclutador(
        self, reclutador_id: int, limite: int = MAXIMO_POR_PAGINA, desplazamiento: int = 0
    ) -> list[PostulacionParaReclutador]:
        """Las de todas sus vacantes, de la más reciente a la más antigua."""
        ...

    def cambiar_estado(
        self,
        postulacion_id: int,
        estado: EstadoPostulacion,
        momento: datetime,
        citacion: Encuentro | None = None,
    ) -> None:
        """Cambia el estado y lo deja como novedad sin ver para el candidato.

        Guarda la citación del candidato seleccionado; en los demás estados la borra.
        """
        ...

    def contar_novedades(self, candidato_id: int) -> int: ...

    def marcar_novedades_vistas(self, candidato_id: int, ids: list[int]) -> None:
        """Solo afecta las postulaciones del candidato; ignora las demás."""
        ...

    def resumen_de_reclutador(self, reclutador_id: int) -> ResumenReclutador: ...

    def detalle(self, postulacion_id: int) -> DetallePostulacion | None:
        """Postulación con el perfil del candidato y su análisis."""
        ...

    def registrar_actividad(self, candidato_id: int, momento: datetime) -> None:
        """Actualiza fecha_ultima_actividad del candidato (postularse es actividad)."""
        ...

    def confirmar(self) -> None: ...
