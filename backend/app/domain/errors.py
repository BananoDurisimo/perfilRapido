"""Errores de dominio compartidos por todos los módulos.

Los casos de uso lanzan estos errores; la capa de interfaz los traduce al
formato único de la API (T05). El mensaje se muestra al usuario: nunca debe
incluir datos personales.
"""

import enum


class TipoError(enum.Enum):
    VALIDACION = "validacion"
    CONFLICTO = "conflicto"
    NO_ENCONTRADO = "no_encontrado"
    NO_AUTENTICADO = "no_autenticado"
    ACCESO_DENEGADO = "acceso_denegado"
    SERVICIO_EXTERNO = "servicio_externo"
    DEMASIADOS_INTENTOS = "demasiados_intentos"


class ErrorDominio(Exception):
    tipo: TipoError = TipoError.VALIDACION

    def __init__(self, codigo: str, mensaje: str) -> None:
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje


class NoAutenticado(ErrorDominio):
    tipo = TipoError.NO_AUTENTICADO

    def __init__(self) -> None:
        super().__init__("NO_AUTENTICADO", "Debe iniciar sesión.")


class AccesoDenegado(ErrorDominio):
    tipo = TipoError.ACCESO_DENEGADO

    def __init__(self) -> None:
        super().__init__("ACCESO_DENEGADO", "No tiene permiso para realizar esta acción.")


class DemasiadosIntentos(ErrorDominio):
    """Bloqueo temporal (PROJECT_SPEC.md 18): informa cuándo se puede reintentar."""

    tipo = TipoError.DEMASIADOS_INTENTOS

    def __init__(self, reintentar_en_segundos: int) -> None:
        minutos = max(1, -(-reintentar_en_segundos // 60))
        super().__init__(
            "DEMASIADOS_INTENTOS",
            f"Demasiados intentos. Intente de nuevo en {minutos} minuto(s).",
        )
        self.reintentar_en_segundos = reintentar_en_segundos
