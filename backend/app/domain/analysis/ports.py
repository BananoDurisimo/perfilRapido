"""Puertos del módulo de análisis."""

from typing import Protocol

from app.domain.analysis.entities import (
    Analisis,
    DatosParaAnalisis,
    EstadoAnalisis,
    ResultadoAnalisis,
)


class ProveedorIA(Protocol):
    def analizar(self, mensaje: str) -> ResultadoAnalisis:
        """Envía el mensaje (perfil anonimizado y vacante) y devuelve el resultado validado.

        Lanza ErrorProveedorIA o RespuestaIAInvalida.
        """
        ...


class AnonimizadorIA(Protocol):
    def anonimizar_para_ia(self, texto: str, nombres: list[str] | None = None) -> str: ...


class RepositorioAnalisis(Protocol):
    def obtener_o_crear(self, postulacion_id: int) -> Analisis:
        """Análisis de la postulación; si no existe, lo crea pendiente."""
        ...

    def obtener(self, postulacion_id: int) -> Analisis | None: ...

    def datos_para_analisis(self, postulacion_id: int) -> DatosParaAnalisis | None: ...

    def cambiar_estado(self, postulacion_id: int, estado: EstadoAnalisis) -> None: ...

    def guardar_resultado(self, postulacion_id: int, resultado: ResultadoAnalisis) -> None:
        """Guarda el resultado y deja el análisis completado."""
        ...

    def pendientes_o_con_error(self) -> list[int]:
        """Ids de postulaciones cuyo análisis quedó pendiente o con error."""
        ...

    def confirmar(self) -> None: ...
