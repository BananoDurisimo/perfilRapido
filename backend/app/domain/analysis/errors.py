"""Errores del análisis con IA.

Ambos dejan el análisis en estado de error, que el reclutador puede reintentar.
El detalle técnico va al log (sin datos personales), nunca al usuario.
"""

from app.domain.errors import ErrorDominio, TipoError


class ErrorProveedorIA(ErrorDominio):
    """El proveedor no respondió, rechazó la solicitud o no está configurado."""

    tipo = TipoError.SERVICIO_EXTERNO

    def __init__(self, motivo: str) -> None:
        super().__init__(
            "ERROR_PROVEEDOR_IA", "No se pudo completar el análisis. Puede reintentarlo."
        )
        self.motivo = motivo


class RespuestaIAInvalida(ErrorDominio):
    """La respuesta no cumple el formato esperado."""

    tipo = TipoError.SERVICIO_EXTERNO

    def __init__(self, motivo: str) -> None:
        super().__init__(
            "RESPUESTA_IA_INVALIDA",
            "El análisis devolvió un resultado inválido. Puede reintentarlo.",
        )
        self.motivo = motivo


class AnalisisNoEncontrado(ErrorDominio):
    tipo = TipoError.NO_ENCONTRADO

    def __init__(self) -> None:
        super().__init__("ANALISIS_NO_ENCONTRADO", "La postulación no tiene análisis.")


class AnalisisNoReintentable(ErrorDominio):
    tipo = TipoError.CONFLICTO

    def __init__(self) -> None:
        super().__init__(
            "ANALISIS_NO_REINTENTABLE",
            "Solo se reintenta un análisis pendiente o con error.",
        )
