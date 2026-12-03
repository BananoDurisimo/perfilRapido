"""Entidades y reglas del módulo de usuarios (T06).

Reglas de PROJECT_SPEC.md:

- RN-03: la cuenta del candidato solo se crea si acepta la política de datos; se
  registran la fecha y la versión aceptada.
- RN-04: el candidato solo inicia sesión con el correo verificado.
"""

import enum
from dataclasses import dataclass
from datetime import datetime, timedelta

# Versión vigente de la política de tratamiento de datos (Ley 1581 de 2012).
# Si la política cambia, se sube la versión y los candidatos la aceptan de nuevo.
VERSION_POLITICA_DATOS = "1.1"

# Vigencia del enlace de verificación de correo.
VIGENCIA_VERIFICACION = timedelta(hours=24)

# Vigencia del enlace de recuperación de contraseña.
VIGENCIA_RECUPERACION = timedelta(hours=1)

# Sesión (Constitución 6): acceso de 15 minutos y renovación de 7 días con revocación.
VIGENCIA_ACCESO = timedelta(minutes=15)
VIGENCIA_RENOVACION = timedelta(days=7)


class NombreRol(enum.StrEnum):
    ADMINISTRADOR = "administrador"
    RECLUTADOR = "reclutador"
    CANDIDATO = "candidato"


class EstadoUsuario(enum.StrEnum):
    PENDIENTE_VERIFICACION = "pendiente_verificacion"
    ACTIVO = "activo"
    INACTIVO = "inactivo"


class TipoToken(enum.StrEnum):
    VERIFICACION_CORREO = "verificacion_correo"
    RECUPERACION_CONTRASENA = "recuperacion_contrasena"
    # Token de renovación de sesión: se rota en cada uso y se puede revocar.
    RENOVACION_SESION = "renovacion_sesion"


@dataclass
class Usuario:
    id: int
    nombre: str
    correo: str
    rol: NombreRol
    estado: EstadoUsuario
    correo_verificado: bool

    def puede_ingresar(self) -> bool:
        """RN-04 (CP-03): una cuenta sin correo verificado o inactiva no ingresa."""
        return self.estado == EstadoUsuario.ACTIVO and self.correo_verificado


@dataclass
class TokenCuenta:
    id: int
    usuario_id: int
    tipo: TipoToken
    fecha_vencimiento: datetime
    usado: bool

    def es_valido(self, ahora: datetime) -> bool:
        return not self.usado and ahora < self.fecha_vencimiento


@dataclass(frozen=True)
class ParTokens:
    acceso: str
    renovacion: str
    acceso_expira_en: int  # segundos


def normalizar_correo(correo: str) -> str:
    """Los correos se comparan sin mayúsculas ni espacios."""
    return correo.strip().lower()
