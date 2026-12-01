"""Errores del módulo de usuarios (PROJECT_SPEC.md sección 18)."""

from app.domain.errors import ErrorDominio, TipoError


class PoliticaNoAceptada(ErrorDominio):
    tipo = TipoError.VALIDACION

    def __init__(self) -> None:
        super().__init__(
            "POLITICA_NO_ACEPTADA",
            "Para crear la cuenta debe aceptar la política de tratamiento de datos.",
        )


class CorreoYaRegistrado(ErrorDominio):
    tipo = TipoError.CONFLICTO

    def __init__(self) -> None:
        super().__init__("CORREO_YA_REGISTRADO", "Ya existe una cuenta con ese correo.")


class EnlaceInvalido(ErrorDominio):
    tipo = TipoError.VALIDACION

    def __init__(self) -> None:
        super().__init__(
            "ENLACE_INVALIDO",
            "El enlace no es válido, ya se usó o venció. Puede solicitar uno nuevo.",
        )


class ErrorServicioCorreo(ErrorDominio):
    tipo = TipoError.SERVICIO_EXTERNO

    def __init__(self) -> None:
        super().__init__(
            "ERROR_SERVICIO_CORREO",
            "No se pudo enviar el correo. Intente de nuevo en unos minutos.",
        )
