"""Puertos del módulo de análisis."""

from typing import Protocol

from app.domain.analysis.entities import (
    Analisis,
    DatosParaAnalisis,
    EstadoAnalisis,
    ResultadoAnalisis,
    TraduccionAnalisis,
)
from app.domain.vacancies.entities import TextosVacante


class ProveedorIA(Protocol):
    def analizar(self, mensaje: str) -> ResultadoAnalisis:
        """Envía el mensaje (perfil anonimizado y vacante) y devuelve el resultado validado.

        El resultado viene en español con su versión en inglés.
        Lanza ErrorProveedorIA o RespuestaIAInvalida.
        """
        ...

    def traducir_vacante(self, textos: TextosVacante) -> dict[str, TextosVacante]:
        """Ver TraductorVacantes: el mismo proveedor traduce las ofertas."""
        ...

    def traducir_analisis(self, resultado: ResultadoAnalisis) -> TraduccionAnalisis:
        """Versión en inglés de un análisis que se guardó solo en español.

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

    def tomar(self, postulacion_id: int) -> bool:
        """Pasa a "en procesamiento" solo si es reintentable, de forma atómica.

        Devuelve False si otro proceso ya lo tomó o ya está completado: así dos
        reintentos a la vez no llaman dos veces a la IA.
        """
        ...

    def guardar_resultado(self, postulacion_id: int, resultado: ResultadoAnalisis) -> None:
        """Guarda el resultado y deja el análisis completado."""
        ...

    def guardar_traduccion(self, postulacion_id: int, traduccion: TraduccionAnalisis) -> None: ...

    def pendientes_o_con_error(self) -> list[int]:
        """Ids de postulaciones cuyo análisis es reintentable (pendiente, con error o
        en procesamiento desde hace más de PLAZO_PROCESAMIENTO)."""
        ...

    def confirmar(self) -> None: ...
