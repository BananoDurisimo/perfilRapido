"""Repositorio de usuarios con SQLAlchemy (T06)."""

from datetime import datetime

from sqlalchemy import delete, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.domain.users.entities import (
    EstadoUsuario,
    NombreRol,
    TipoToken,
    TokenCuenta,
    Usuario,
)
from app.domain.users.errors import CorreoYaRegistrado
from app.infrastructure.database import models


def _a_entidad(fila: models.Usuario) -> Usuario:
    return Usuario(
        id=fila.id,
        nombre=fila.nombre,
        correo=fila.correo,
        rol=fila.rol.nombre,
        estado=fila.estado,
        correo_verificado=fila.correo_verificado,
    )


class RepositorioUsuariosSQL:
    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def buscar_por_correo(self, correo: str) -> Usuario | None:
        fila = self._sesion.scalar(select(models.Usuario).where(models.Usuario.correo == correo))
        return _a_entidad(fila) if fila else None

    def buscar_por_id(self, usuario_id: int) -> Usuario | None:
        fila = self._sesion.get(models.Usuario, usuario_id)
        return _a_entidad(fila) if fila else None

    def obtener_hash_contrasena(self, usuario_id: int) -> str:
        return self._sesion.scalar(
            select(models.Usuario.contrasena_hash).where(models.Usuario.id == usuario_id)
        )

    def actualizar_contrasena(self, usuario_id: int, contrasena_hash: str) -> None:
        self._sesion.execute(
            update(models.Usuario)
            .where(models.Usuario.id == usuario_id)
            .values(contrasena_hash=contrasena_hash)
        )

    # --- Administración (T09) ---
    def listar(
        self, rol: NombreRol | None = None, estado: EstadoUsuario | None = None
    ) -> list[Usuario]:
        consulta = select(models.Usuario).join(models.Rol).order_by(models.Usuario.id)
        if rol is not None:
            consulta = consulta.where(models.Rol.nombre == rol)
        if estado is not None:
            consulta = consulta.where(models.Usuario.estado == estado)
        return [_a_entidad(fila) for fila in self._sesion.scalars(consulta)]

    def crear_interno(
        self, nombre: str, correo: str, contrasena_hash: str, rol: NombreRol
    ) -> Usuario:
        usuario = models.Usuario(
            nombre=nombre,
            correo=correo,
            contrasena_hash=contrasena_hash,
            rol=self._rol(rol),
            estado=EstadoUsuario.ACTIVO,
            correo_verificado=True,
        )
        self._sesion.add(usuario)
        self._flush_correo_unico()
        return _a_entidad(usuario)

    def actualizar_datos(self, usuario_id: int, nombre: str, correo: str, rol: NombreRol) -> None:
        fila = self._sesion.get(models.Usuario, usuario_id)
        fila.nombre = nombre
        fila.correo = correo
        fila.rol = self._rol(rol)
        self._flush_correo_unico()

    def cambiar_estado(self, usuario_id: int, estado: EstadoUsuario) -> None:
        self._sesion.execute(
            update(models.Usuario).where(models.Usuario.id == usuario_id).values(estado=estado)
        )

    def tiene_vacantes(self, usuario_id: int) -> bool:
        return (
            self._sesion.scalar(
                select(models.Vacante.id).where(models.Vacante.reclutador_id == usuario_id).limit(1)
            )
            is not None
        )

    def eliminar(self, usuario_id: int) -> None:
        # Las llaves foráneas borran en cascada perfil, autorización, habilidades,
        # tokens, postulaciones y análisis; la auditoría conserva el registro sin usuario.
        self._sesion.execute(delete(models.Usuario).where(models.Usuario.id == usuario_id))

    def _rol(self, rol: NombreRol) -> models.Rol:
        return self._sesion.scalar(select(models.Rol).where(models.Rol.nombre == rol))

    def _flush_correo_unico(self) -> None:
        try:
            self._sesion.flush()
        except IntegrityError as exc:
            self._sesion.rollback()
            raise CorreoYaRegistrado() from exc

    def registrar_actividad_candidato(self, usuario_id: int, momento: datetime) -> None:
        self._sesion.execute(
            update(models.Candidato)
            .where(models.Candidato.usuario_id == usuario_id)
            .values(fecha_ultima_actividad=momento)
        )

    def crear_candidato(
        self, nombre: str, correo: str, contrasena_hash: str, version_politica: str
    ) -> Usuario:
        rol = self._sesion.scalar(
            select(models.Rol).where(models.Rol.nombre == NombreRol.CANDIDATO)
        )
        usuario = models.Usuario(
            nombre=nombre,
            correo=correo,
            contrasena_hash=contrasena_hash,
            rol=rol,
            estado=EstadoUsuario.PENDIENTE_VERIFICACION,
            correo_verificado=False,
        )
        self._sesion.add(usuario)
        try:
            self._sesion.flush()
        except IntegrityError as exc:
            # La restricción única del correo también cubre dos registros simultáneos.
            self._sesion.rollback()
            raise CorreoYaRegistrado() from exc

        candidato = models.Candidato(usuario_id=usuario.id)
        self._sesion.add(candidato)
        self._sesion.flush()
        self._sesion.add(
            models.Autorizacion(candidato_id=candidato.id, version_politica=version_politica)
        )
        self._sesion.flush()
        return _a_entidad(usuario)

    def activar(self, usuario_id: int) -> None:
        self._sesion.execute(
            update(models.Usuario)
            .where(models.Usuario.id == usuario_id)
            .values(estado=EstadoUsuario.ACTIVO, correo_verificado=True)
        )

    def guardar_token(
        self, usuario_id: int, tipo: TipoToken, token_hash: str, vence: datetime
    ) -> None:
        self._sesion.add(
            models.TokenCuenta(
                usuario_id=usuario_id, tipo=tipo, token_hash=token_hash, fecha_vencimiento=vence
            )
        )
        self._sesion.flush()

    def buscar_token(self, token_hash: str, tipo: TipoToken) -> TokenCuenta | None:
        fila = self._sesion.scalar(
            select(models.TokenCuenta).where(
                models.TokenCuenta.token_hash == token_hash, models.TokenCuenta.tipo == tipo
            )
        )
        if fila is None:
            return None
        return TokenCuenta(
            id=fila.id,
            usuario_id=fila.usuario_id,
            tipo=fila.tipo,
            fecha_vencimiento=fila.fecha_vencimiento,
            usado=fila.usado,
        )

    def marcar_token_usado(self, token_id: int) -> bool:
        # Solo marca si seguía sin usar: dos usos simultáneos no pueden ganar ambos.
        resultado = self._sesion.execute(
            update(models.TokenCuenta)
            .where(models.TokenCuenta.id == token_id, models.TokenCuenta.usado.is_(False))
            .values(usado=True)
        )
        return resultado.rowcount == 1

    def invalidar_tokens(self, usuario_id: int, tipo: TipoToken) -> None:
        self._sesion.execute(
            update(models.TokenCuenta)
            .where(
                models.TokenCuenta.usuario_id == usuario_id,
                models.TokenCuenta.tipo == tipo,
                models.TokenCuenta.usado.is_(False),
            )
            .values(usado=True)
        )

    def borrar_tokens_vencidos(self, ahora: datetime) -> int:
        """Borra los enlaces y sesiones vencidos. Un token usado pero vigente se conserva:
        sirve para detectar la reutilización de un token de renovación rotado."""
        resultado = self._sesion.execute(
            delete(models.TokenCuenta).where(models.TokenCuenta.fecha_vencimiento < ahora)
        )
        return resultado.rowcount

    def confirmar(self) -> None:
        self._sesion.commit()
