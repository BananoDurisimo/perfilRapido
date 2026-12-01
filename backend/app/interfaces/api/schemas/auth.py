"""Esquemas de entrada y salida de registro y verificación (T06).

El registro no pide atributos protegidos (RF-01): solo nombre, correo,
contraseña y la aceptación de la política.
"""

from pydantic import BaseModel, Field

# Validación básica de formato; la verificación real es el enlace enviado al correo.
PATRON_CORREO = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class SolicitudRegistro(BaseModel):
    nombre: str = Field(min_length=2, max_length=150)
    correo: str = Field(max_length=254, pattern=PATRON_CORREO)
    contrasena: str = Field(min_length=8, max_length=128)
    acepta_politica: bool


class RespuestaRegistro(BaseModel):
    mensaje: str
    correo_enviado: bool


class SolicitudVerificacion(BaseModel):
    token: str = Field(min_length=10, max_length=200)


class SolicitudReenvio(BaseModel):
    correo: str = Field(max_length=254, pattern=PATRON_CORREO)


class RespuestaMensaje(BaseModel):
    mensaje: str


# --- Sesión (T07) ---


class SolicitudLogin(BaseModel):
    correo: str = Field(max_length=254)
    contrasena: str = Field(min_length=1, max_length=128)


class SolicitudRenovacion(BaseModel):
    token_renovacion: str = Field(min_length=10, max_length=200)


class RespuestaSesion(BaseModel):
    token_acceso: str
    token_renovacion: str
    tipo_token: str = "bearer"
    expira_en: int = Field(description="Segundos de vigencia del token de acceso")
    rol: str
    nombre: str


class RespuestaUsuario(BaseModel):
    id: int
    nombre: str
    correo: str
    rol: str


# --- Recuperación de contraseña (T08) ---


class SolicitudRecuperacion(BaseModel):
    correo: str = Field(max_length=254, pattern=PATRON_CORREO)


class SolicitudRestablecimiento(BaseModel):
    token: str = Field(min_length=10, max_length=200)
    nueva_contrasena: str = Field(min_length=8, max_length=128)
