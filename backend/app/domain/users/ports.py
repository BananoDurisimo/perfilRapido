"""Puertos del módulo de usuarios: lo que los casos de uso necesitan de afuera.

La infraestructura los implementa (base de datos, Argon2, Brevo); las pruebas
unitarias usan implementaciones en memoria.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from app.domain.job_applications.ports import NotificadorDecision
from app.domain.users.entities import EstadoUsuario, NombreRol, TipoToken, TokenCuenta, Usuario


class RepositorioUsuarios(Protocol):
    def buscar_por_correo(self, correo: str) -> Usuario | None: ...

    def buscar_por_id(self, usuario_id: int) -> Usuario | None: ...

    def obtener_hash_contrasena(self, usuario_id: int) -> str: ...

    def actualizar_contrasena(self, usuario_id: int, contrasena_hash: str) -> None: ...

    # --- Administración (T09) ---
    def listar(
        self, rol: NombreRol | None = None, estado: EstadoUsuario | None = None
    ) -> list[Usuario]: ...

    def crear_interno(
        self, nombre: str, correo: str, contrasena_hash: str, rol: NombreRol
    ) -> Usuario:
        """Crea un administrador o reclutador activo. Lanza CorreoYaRegistrado."""
        ...

    def actualizar_datos(self, usuario_id: int, nombre: str, correo: str, rol: NombreRol) -> None:
        """Lanza CorreoYaRegistrado si el correo nuevo ya es de otra cuenta."""
        ...

    def cambiar_estado(self, usuario_id: int, estado: EstadoUsuario) -> None: ...

    def tiene_vacantes(self, usuario_id: int) -> bool:
        """Si el usuario es dueño de alguna vacante (impide eliminarlo)."""
        ...

    def eliminar(self, usuario_id: int) -> None:
        """Borra la cuenta; la base elimina en cascada sus datos asociados."""
        ...

    def registrar_actividad_candidato(self, usuario_id: int, momento: datetime) -> None:
        """Actualiza fecha_ultima_actividad (controla el borrado por inactividad)."""
        ...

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


class EnviadorCorreo(NotificadorDecision, Protocol):
    def enviar_verificacion(self, nombre: str, correo: str, enlace: str) -> None:
        """Envía el enlace de verificación. Solo recibe nombre y correo (Constitución 6).

        Lanza ErrorServicioCorreo si el servicio falla.
        """
        ...

    def enviar_recuperacion(self, nombre: str, correo: str, enlace: str) -> None:
        """Envía el enlace para restablecer la contraseña. Lanza ErrorServicioCorreo."""
        ...


class Reloj(Protocol):
    def ahora(self) -> datetime: ...


@dataclass(frozen=True)
class DatosAcceso:
    """Lo que trae un token de acceso válido."""

    usuario_id: int
    rol: NombreRol


class EmisorTokensAcceso(Protocol):
    def emitir(self, usuario: Usuario, ahora: datetime) -> str: ...

    def validar(self, token: str) -> DatosAcceso:
        """Lanza NoAutenticado si el token es inválido o venció."""
        ...


class LimitadorIntentos(Protocol):
    def verificar(self, clave: str) -> None:
        """Lanza DemasiadosIntentos si la clave superó el límite."""
        ...

    def registrar(self, clave: str) -> None: ...

    def reiniciar(self, clave: str) -> None: ...
