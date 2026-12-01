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


class CredencialesInvalidas(ErrorDominio):
    """Mismo mensaje si el correo no existe o la contraseña es incorrecta (CP-04)."""

    tipo = TipoError.NO_AUTENTICADO

    def __init__(self) -> None:
        super().__init__("CREDENCIALES_INVALIDAS", "El correo o la contraseña no son válidos.")


class CorreoNoVerificado(ErrorDominio):
    tipo = TipoError.ACCESO_DENEGADO

    def __init__(self) -> None:
        super().__init__(
            "CORREO_NO_VERIFICADO",
            "Debe verificar su correo antes de ingresar. Puede solicitar un nuevo enlace.",
        )


class CuentaInactiva(ErrorDominio):
    tipo = TipoError.ACCESO_DENEGADO

    def __init__(self) -> None:
        super().__init__("CUENTA_INACTIVA", "La cuenta está desactivada.")


class SesionInvalida(ErrorDominio):
    tipo = TipoError.NO_AUTENTICADO

    def __init__(self) -> None:
        super().__init__("SESION_INVALIDA", "La sesión venció. Inicie sesión de nuevo.")


class UsuarioNoEncontrado(ErrorDominio):
    tipo = TipoError.NO_ENCONTRADO

    def __init__(self) -> None:
        super().__init__("USUARIO_NO_ENCONTRADO", "El usuario no existe.")


class OperacionNoPermitida(ErrorDominio):
    """Regla de administración que impide la operación (el mensaje explica cuál)."""

    tipo = TipoError.CONFLICTO
