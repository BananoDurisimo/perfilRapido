"""Errores del módulo de vacantes."""

from app.domain.errors import ErrorDominio, TipoError


class VacanteNoEncontrada(ErrorDominio):
    """También se usa cuando la vacante es de otro reclutador o no está publicada para
    un candidato: no se revela que existe."""

    tipo = TipoError.NO_ENCONTRADO

    def __init__(self) -> None:
        super().__init__("VACANTE_NO_ENCONTRADA", "La vacante no existe o no está disponible.")


class TransicionNoPermitida(ErrorDominio):
    tipo = TipoError.CONFLICTO

    def __init__(self, mensaje: str) -> None:
        super().__init__("TRANSICION_NO_PERMITIDA", mensaje)
