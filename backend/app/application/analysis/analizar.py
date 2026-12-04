"""Análisis de una postulación con la IA (T16: RF-13 y RF-14).

pendiente → en procesamiento → completado, o error si el proveedor falla o responde
con un formato inválido. Un análisis con error o pendiente se puede reintentar (T17), y
también uno que quedó "en procesamiento" más de PLAZO_PROCESAMIENTO (el servidor se
reinició a mitad).
"""

import logging

from app.application.analysis.mensaje import construir_mensaje
from app.domain.analysis.entities import Analisis, EstadoAnalisis
from app.domain.analysis.errors import (
    AnalisisNoEncontrado,
    AnalisisNoReintentable,
    ErrorProveedorIA,
    RespuestaIAInvalida,
)
from app.domain.analysis.ports import AnonimizadorIA, ProveedorIA, RepositorioAnalisis

logger = logging.getLogger("perfilrapido.analisis")


class ServicioAnalisis:
    def __init__(
        self,
        repositorio: RepositorioAnalisis,
        proveedor: ProveedorIA,
        anonimizador: AnonimizadorIA,
    ) -> None:
        self._repo = repositorio
        self._proveedor = proveedor
        self._anonimizador = anonimizador

    def preparar(self, postulacion_id: int) -> Analisis:
        """Crea el análisis pendiente de una postulación nueva."""
        analisis = self._repo.obtener_o_crear(postulacion_id)
        self._repo.confirmar()
        return analisis

    def marcar_para_reintento(self, postulacion_id: int) -> Analisis:
        """Deja pendiente un análisis con error o pendiente para volver a ejecutarlo.

        Lanza AnalisisNoReintentable si está en procesamiento o ya se completó.
        """
        analisis = self._repo.obtener_o_crear(postulacion_id)
        if not analisis.reintentable:
            raise AnalisisNoReintentable()
        self._repo.cambiar_estado(postulacion_id, EstadoAnalisis.PENDIENTE)
        self._repo.confirmar()
        return self._repo.obtener(postulacion_id)

    def pendientes_o_con_error(self) -> list[int]:
        return self._repo.pendientes_o_con_error()

    def traducir(self, postulacion_id: int) -> Analisis:
        """Agrega la versión en inglés a un análisis completado que no la tiene (RNF-03)."""
        analisis = self._repo.obtener(postulacion_id)
        if analisis is None or analisis.resultado is None:
            raise AnalisisNoEncontrado()
        if analisis.resultado.traduccion_en is not None:
            return analisis
        self._repo.confirmar()  # La traducción tarda: no se deja abierta la transacción.
        traduccion = self._proveedor.traducir_analisis(analisis.resultado)
        # Un reintento pudo reemplazar el análisis mientras se traducía.
        actual = self._repo.obtener(postulacion_id)
        if actual is not None and actual.resultado == analisis.resultado:
            self._repo.guardar_traduccion(postulacion_id, traduccion)
            self._repo.confirmar()
        return self._repo.obtener(postulacion_id)

    def analizar(self, postulacion_id: int) -> Analisis:
        datos = self._repo.datos_para_analisis(postulacion_id)
        if datos is None:
            raise AnalisisNoEncontrado()
        self._repo.obtener_o_crear(postulacion_id)
        tomado = self._repo.tomar(postulacion_id)
        self._repo.confirmar()
        if not tomado:
            # Otro proceso lo está ejecutando o ya terminó (por ejemplo, un doble clic en
            # "Reintentar"): no se llama dos veces a la IA.
            return self._repo.obtener(postulacion_id)

        try:
            resultado = self._proveedor.analizar(construir_mensaje(datos, self._anonimizador))
        except (ErrorProveedorIA, RespuestaIAInvalida) as error:
            logger.warning(
                "Análisis con error postulacion_id=%s codigo=%s motivo=%s",
                postulacion_id,
                error.codigo,
                error.motivo,
            )
            self._repo.cambiar_estado(postulacion_id, EstadoAnalisis.ERROR)
            self._repo.confirmar()
        except Exception:
            # Cualquier otro fallo también deja el análisis reintentable, nunca colgado.
            logger.exception("Fallo inesperado en el análisis postulacion_id=%s", postulacion_id)
            self._repo.cambiar_estado(postulacion_id, EstadoAnalisis.ERROR)
            self._repo.confirmar()
        else:
            self._repo.guardar_resultado(postulacion_id, resultado)
            self._repo.confirmar()
            logger.info(
                "Análisis completado postulacion_id=%s nivel=%s",
                postulacion_id,
                resultado.nivel_coincidencia,
            )
        return self._repo.obtener(postulacion_id)
