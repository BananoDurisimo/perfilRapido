"""Traducción de las vacantes al español y al inglés (RF-07, RNF-03).

Se hace en segundo plano al crear, modificar o publicar una vacante. Si el proveedor
falla, la vacante sigue funcionando: se muestra con sus textos originales.
"""

import logging
import time

from app.domain.analysis.errors import ErrorProveedorIA, RespuestaIAInvalida
from app.domain.vacancies.entities import IDIOMAS
from app.domain.vacancies.ports import RepositorioVacantes, TraductorVacantes

logger = logging.getLogger("perfilrapido.traduccion")


class ServicioTraduccionVacantes:
    def __init__(self, repositorio: RepositorioVacantes, traductor: TraductorVacantes) -> None:
        self._repo = repositorio
        self._traductor = traductor

    def traducir(self, vacante_id: int) -> bool:
        """Traduce la vacante si hace falta. Devuelve False si el proveedor falló."""
        vacante = self._repo.obtener(vacante_id)
        if vacante is None or vacante.traducciones is not None:
            return True
        originales = vacante.textos
        self._repo.confirmar()  # La traducción tarda: no se deja abierta la transacción.
        try:
            traducciones = self._traductor.traducir_vacante(originales)
        except (ErrorProveedorIA, RespuestaIAInvalida) as error:
            logger.warning(
                "Vacante sin traducir vacante_id=%s codigo=%s motivo=%s",
                vacante_id,
                error.codigo,
                error.motivo,
            )
            return False
        if set(traducciones) != set(IDIOMAS):
            logger.warning("Traducción incompleta vacante_id=%s", vacante_id)
            return False
        # Mientras se traducía pudieron editarla o eliminarla: esa traducción ya no sirve.
        actual = self._repo.obtener(vacante_id)
        if actual is None or actual.textos != originales:
            return True
        self._repo.guardar_traducciones(vacante_id, traducciones)
        self._repo.confirmar()
        logger.info("Vacante traducida vacante_id=%s", vacante_id)
        return True

    def traducir_pendientes(self, limite: int, segundos: float) -> int:
        """Traduce las publicadas que falten, sin pasar del tiempo dado.

        Se detiene en el primer fallo del proveedor. Devuelve cuántas tradujo.
        """
        inicio = time.monotonic()
        traducidas = 0
        for vacante_id in self._repo.publicadas_sin_traducir(limite):
            if time.monotonic() - inicio > segundos or not self.traducir(vacante_id):
                break
            traducidas += 1
        return traducidas
