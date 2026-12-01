"""Puertos del módulo de usuarios: lo que los casos de uso necesitan de afuera.

La infraestructura los implementa (base de datos, Argon2, Brevo); las pruebas
unitarias usan implementaciones en memoria.
"""

from datetime import datetime
from typing import Protocol

from app.domain.users.entities import TipoToken, TokenCuenta, Usuario


class RepositorioUsuarios(Protocol):
    def buscar_por_correo(self, correo: str) -> Usuario | None: ...

    def crear_candidato(
        self, nombre: str, correo: str, contrasena_hash: str, version_politica: str
    ) -> Usuario:
        """Crea el usuario pendiente de verificación, su perfil de candidato y la
        autorización con la fecha y la versión de la política.

        Lanza CorreoYaRegistrado si el correo ya existe.
        """
        ...

    def activar(self, usuario_id: int) -> None:
        """Marca el correo como verificado y la cuenta como activa."""
        ...

    def guardar_token(
        self, usuario_id: int, tipo: TipoToken, token_hash: str, vence: datetime
    ) -> None: ...

    def buscar_token(self, token_hash: str, tipo: TipoToken) -> TokenCuenta | None: ...

    def marcar_token_usado(self, token_id: int) -> bool:
        """Marca el token como usado; devuelve False si ya estaba usado."""
        ...

    def invalidar_tokens(self, usuario_id: int, tipo: TipoToken) -> None:
        """Marca como usados los tokens pendientes de ese tipo (al reenviar el enlace)."""
        ...

    def confirmar(self) -> None:
        """Guarda los cambios de la operación como una sola transacción."""
        ...


class HasherContrasenas(Protocol):
    def hashear(self, contrasena: str) -> str: ...

    def verificar(self, contrasena_hash: str, contrasena: str) -> bool: ...


class GeneradorTokens(Protocol):
    def generar(self) -> str:
        """Token aleatorio que se envía al usuario (nunca se guarda)."""
        ...

    def hashear(self, token: str) -> str:
        """Hash del token: es lo único que se guarda en la base."""
        ...


class EnviadorCorreo(Protocol):
    def enviar_verificacion(self, nombre: str, correo: str, enlace: str) -> None:
        """Envía el enlace de verificación. Solo recibe nombre y correo (Constitución 6).

        Lanza ErrorServicioCorreo si el servicio falla.
        """
        ...


class Reloj(Protocol):
    def ahora(self) -> datetime: ...
