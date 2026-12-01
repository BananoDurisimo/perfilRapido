"""Inyección de dependencias de la API: arma los casos de uso con su infraestructura."""

from functools import lru_cache
from typing import Annotated
from urllib.parse import quote

from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.users.registro import ServicioRegistro
from app.domain.users.ports import EnviadorCorreo
from app.infrastructure.database.repositorio_usuarios import RepositorioUsuariosSQL
from app.infrastructure.database.session import obtener_sesion
from app.infrastructure.email.brevo import EnviadorBrevo
from app.infrastructure.email.consola import EnviadorConsola
from app.infrastructure.reloj import RelojSistema
from app.infrastructure.security.contrasenas import HasherArgon2
from app.infrastructure.security.tokens import GeneradorTokensSeguro
from app.interfaces.api.config import Configuracion, leer_configuracion


@lru_cache(maxsize=1)
def obtener_configuracion() -> Configuracion:
    return leer_configuracion()


@lru_cache(maxsize=1)
def obtener_enviador_correo() -> EnviadorCorreo:
    config = obtener_configuracion()
    if config.brevo_api_key:
        return EnviadorBrevo(config.brevo_api_key, config.brevo_remitente)
    return EnviadorConsola()


def obtener_servicio_registro(
    sesion: Annotated[Session, Depends(obtener_sesion)],
    correo: Annotated[EnviadorCorreo, Depends(obtener_enviador_correo)],
) -> ServicioRegistro:
    url_frontend = obtener_configuracion().url_frontend
    return ServicioRegistro(
        repositorio=RepositorioUsuariosSQL(sesion),
        hasher=HasherArgon2(),
        tokens=GeneradorTokensSeguro(),
        correo=correo,
        reloj=RelojSistema(),
        construir_enlace=lambda token: f"{url_frontend}/verificar-correo?token={quote(token)}",
    )
