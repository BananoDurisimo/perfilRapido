"""Dobles en memoria de los puertos del módulo de usuarios, para las pruebas unitarias."""

from dataclasses import dataclass, field, replace
from datetime import UTC, datetime

from app.domain.candidates.entities import DatosPerfil, Perfil
from app.domain.users.entities import (
    EstadoUsuario,
    NombreRol,
    TipoToken,
    TokenCuenta,
    Usuario,
)
from app.domain.users.errors import CorreoYaRegistrado, ErrorServicioCorreo

AHORA = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)


@dataclass
class _Token:
    usuario_id: int
    tipo: TipoToken
    token_hash: str
    vence: datetime
    usado: bool = False


@dataclass
class RepositorioEnMemoria:
    usuarios: dict[int, Usuario] = field(default_factory=dict)
    hashes: dict[int, str] = field(default_factory=dict)
    autorizaciones: list[tuple[int, str, datetime]] = field(default_factory=list)
    tokens: list[_Token] = field(default_factory=list)
    confirmaciones: int = 0

    actividad: dict[int, datetime] = field(default_factory=dict)

    def buscar_por_correo(self, correo):
        return next((u for u in self.usuarios.values() if u.correo == correo), None)

    def buscar_por_id(self, usuario_id):
        return self.usuarios.get(usuario_id)

    def obtener_hash_contrasena(self, usuario_id):
        return self.hashes[usuario_id]

    def actualizar_contrasena(self, usuario_id, contrasena_hash):
        self.hashes[usuario_id] = contrasena_hash

    def registrar_actividad_candidato(self, usuario_id, momento):
        self.actividad[usuario_id] = momento

    def listar(self, rol=None, estado=None):
        return [
            u
            for u in self.usuarios.values()
            if (rol is None or u.rol == rol) and (estado is None or u.estado == estado)
        ]

    def crear_interno(self, nombre, correo, contrasena_hash, rol):
        if self.buscar_por_correo(correo):
            raise CorreoYaRegistrado()
        return self.crear_usuario(nombre, correo, contrasena_hash, rol, EstadoUsuario.ACTIVO, True)

    def actualizar_datos(self, usuario_id, nombre, correo, rol):
        otro = self.buscar_por_correo(correo)
        if otro and otro.id != usuario_id:
            raise CorreoYaRegistrado()
        usuario = self.usuarios[usuario_id]
        usuario.nombre, usuario.correo, usuario.rol = nombre, correo, rol

    def cambiar_estado(self, usuario_id, estado):
        self.usuarios[usuario_id].estado = estado

    con_vacantes: set[int] = field(default_factory=set)

    def tiene_vacantes(self, usuario_id):
        return usuario_id in self.con_vacantes

    def eliminar(self, usuario_id):
        self.usuarios.pop(usuario_id)
        self.hashes.pop(usuario_id, None)

    def crear_usuario(self, nombre, correo, contrasena_hash, rol, estado, verificado):
        """Atajo de las pruebas para crear cuentas internas o en cualquier estado."""
        usuario = Usuario(len(self.usuarios) + 1, nombre, correo, rol, estado, verificado)
        self.usuarios[usuario.id] = usuario
        self.hashes[usuario.id] = contrasena_hash
        return usuario

    def crear_candidato(self, nombre, correo, contrasena_hash, version_politica):
        if self.buscar_por_correo(correo):
            raise CorreoYaRegistrado()
        usuario = Usuario(
            id=len(self.usuarios) + 1,
            nombre=nombre,
            correo=correo,
            rol=NombreRol.CANDIDATO,
            estado=EstadoUsuario.PENDIENTE_VERIFICACION,
            correo_verificado=False,
        )
        self.usuarios[usuario.id] = usuario
        self.hashes[usuario.id] = contrasena_hash
        self.autorizaciones.append((usuario.id, version_politica, AHORA))
        return usuario

    def activar(self, usuario_id):
        usuario = self.usuarios[usuario_id]
        usuario.estado = EstadoUsuario.ACTIVO
        usuario.correo_verificado = True

    def guardar_token(self, usuario_id, tipo, token_hash, vence):
        self.tokens.append(_Token(usuario_id, tipo, token_hash, vence))

    def buscar_token(self, token_hash, tipo):
        for indice, t in enumerate(self.tokens):
            if t.token_hash == token_hash and t.tipo == tipo:
                return TokenCuenta(indice, t.usuario_id, t.tipo, t.vence, t.usado)
        return None

    def marcar_token_usado(self, token_id):
        if self.tokens[token_id].usado:
            return False
        self.tokens[token_id].usado = True
        return True

    def invalidar_tokens(self, usuario_id, tipo):
        for t in self.tokens:
            if t.usuario_id == usuario_id and t.tipo == tipo:
                t.usado = True

    def confirmar(self):
        self.confirmaciones += 1


@dataclass
class CorreoEnMemoria:
    enviados: list[tuple[str, str, str]] = field(default_factory=list)
    falla: bool = False

    def enviar_verificacion(self, nombre, correo, enlace):
        if self.falla:
            raise ErrorServicioCorreo()
        self.enviados.append((nombre, correo, enlace))

    def enviar_recuperacion(self, nombre, correo, enlace):
        if self.falla:
            raise ErrorServicioCorreo()
        self.enviados.append((nombre, correo, enlace))

    def enviar_no_seleccionado(self, nombre, correo, cargo, enlace):
        if self.falla:
            raise ErrorServicioCorreo()
        self.enviados.append((nombre, correo, cargo))

    def enviar_seleccionado(self, nombre, correo, cargo, encuentro, enlace):
        if self.falla:
            raise ErrorServicioCorreo()
        self.enviados.append((nombre, correo, cargo, encuentro))

    @property
    def ultimo_token(self) -> str:
        return self.enviados[-1][2].split("token=")[1]


@dataclass
class RelojFijo:
    momento: datetime = AHORA

    def ahora(self):
        return self.momento


@dataclass
class RepositorioCandidatosEnMemoria:
    """Perfiles de candidato en memoria, indexados por usuario_id."""

    perfiles: dict[int, Perfil] = field(default_factory=dict)
    catalogo: list[str] = field(default_factory=list)
    confirmaciones: int = 0

    def agregar_candidato(self, usuario_id: int) -> None:
        self.perfiles[usuario_id] = Perfil(
            candidato_id=usuario_id + 1000,
            usuario_id=usuario_id,
            datos=DatosPerfil(),
            requiere_revision=False,
            fecha_carga_hoja_de_vida=None,
            fecha_ultima_actividad=AHORA,
        )

    def obtener_perfil(self, usuario_id):
        return self.perfiles.get(usuario_id)

    def guardar_perfil(self, usuario_id, datos, requiere_revision, fecha_carga, momento):
        anterior = self.perfiles[usuario_id]
        perfil = replace(
            anterior,
            datos=datos,
            requiere_revision=requiere_revision,
            fecha_carga_hoja_de_vida=fecha_carga or anterior.fecha_carga_hoja_de_vida,
            fecha_ultima_actividad=momento,
        )
        self.perfiles[usuario_id] = perfil
        return perfil

    def eliminar_cuenta(self, usuario_id):
        self.perfiles.pop(usuario_id, None)

    def habilidades_del_catalogo(self):
        return list(self.catalogo)

    def confirmar(self):
        self.confirmaciones += 1
