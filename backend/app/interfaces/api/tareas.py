"""Tareas en segundo plano (T17: RNF-01).

El análisis y la traducción de vacantes se ejecutan con BackgroundTasks de FastAPI
después de enviar la respuesta, con su propia sesión de base de datos (la de la petición
ya se cerró). Si falla, el análisis queda con error y se puede reintentar, y la vacante
conserva sus textos originales.
"""

import logging

from app.domain.analysis.ports import ProveedorIA
from app.infrastructure.database.session import obtener_sesion
from app.interfaces.api.dependencies import (
    crear_servicio_analisis,
    crear_servicio_traduccion,
)

logger = logging.getLogger("perfilrapido.tareas")


def ejecutar_analisis(postulacion_id: int, proveedor: ProveedorIA) -> None:
    sesiones = obtener_sesion()
    sesion = next(sesiones)
    try:
        crear_servicio_analisis(sesion, proveedor).analizar(postulacion_id)
    except Exception:
        # El servicio ya deja el análisis con error; esto cubre fallos de la base.
        logger.exception("No se pudo ejecutar el análisis postulacion_id=%s", postulacion_id)
    finally:
        sesiones.close()


def ejecutar_traduccion_vacante(vacante_id: int, proveedor: ProveedorIA) -> None:
    sesiones = obtener_sesion()
    sesion = next(sesiones)
    try:
        crear_servicio_traduccion(sesion, proveedor).traducir(vacante_id)
    except Exception:
        logger.exception("No se pudo traducir la vacante vacante_id=%s", vacante_id)
    finally:
        sesiones.close()
