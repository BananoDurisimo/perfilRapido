"""Esquemas de la administración de usuarios (T09: RF-05)."""

from typing import Literal

from pydantic import BaseModel, Field

from app.interfaces.api.schemas.auth import PATRON_CORREO

RolInterno = Literal["administrador", "reclutador"]


class SolicitudCrearUsuario(BaseModel):
    nombre: str = Field(min_length=2, max_length=150)
    correo: str = Field(max_length=254, pattern=PATRON_CORREO)
    contrasena: str = Field(min_length=8, max_length=128)
    rol: RolInterno


class SolicitudModificarUsuario(BaseModel):
    nombre: str | None = Field(default=None, min_length=2, max_length=150)
    correo: str | None = Field(default=None, max_length=254, pattern=PATRON_CORREO)
    contrasena: str | None = Field(default=None, min_length=8, max_length=128)
    rol: RolInterno | None = None


class UsuarioAdministrado(BaseModel):
    id: int
    nombre: str
    correo: str
    rol: str
    estado: str
    correo_verificado: bool
