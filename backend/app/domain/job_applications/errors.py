"""Errores del módulo de postulaciones (PROJECT_SPEC.md sección 18)."""

from app.domain.errors import ErrorDominio, TipoError


class PostulacionDuplicada(ErrorDominio):
    tipo = TipoError.CONFLICTO

    def __init__(self) -> None:
        super().__init__("POSTULACION_DUPLICADA", "Ya te postulaste a esta vacante.")


class SinHojaDeVida(ErrorDominio):
    tipo = TipoError.VALIDACION

    def __init__(self) -> None:
        super().__init__(
            "SIN_HOJA_DE_VIDA", "Carga tu hoja de vida antes de postularte a una vacante."
        )


class VacanteNoPublicada(ErrorDominio):
    tipo = TipoError.CONFLICTO

    def __init__(self) -> None:
        super().__init__("VACANTE_NO_PUBLICADA", "La vacante no está publicada o ya se cerró.")


class PostulacionNoEncontrada(ErrorDominio):
    tipo = TipoError.NO_ENCONTRADO

    def __init__(self) -> None:
        super().__init__("POSTULACION_NO_ENCONTRADA", "La postulación no existe.")
