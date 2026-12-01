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


class ErrorDominio(Exception):
    tipo: TipoError = TipoError.VALIDACION

    def __init__(self, codigo: str, mensaje: str) -> None:
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
