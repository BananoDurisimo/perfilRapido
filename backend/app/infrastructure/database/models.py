"""Modelos de base de datos de PerfilRápido (T04).

Corresponden a las entidades de PROJECT_SPEC.md sección 11 y a los estados de
la sección 12. Reglas de privacidad que se reflejan aquí:

- El candidato no guarda atributos protegidos ni dirección de residencia.
- Los tokens de cuenta se guardan solo como hash.
- La auditoría no guarda datos personales en el detalle.
"""

import enum
from datetime import date, datetime, time

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    String,
    Text,
    Time,
    UniqueConstraint,
    func,
    true,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.analysis.entities import EstadoAnalisis, NivelCoincidencia
from app.domain.job_applications.entities import EstadoPostulacion
from app.domain.users.entities import EstadoUsuario, NombreRol, TipoToken
from app.domain.vacancies.entities import EstadoVacante, Jornada, Modalidad, TipoContrato
from app.infrastructure.database.base import Base


# --- Estados y valores fijos (PROJECT_SPEC.md sección 12) ---
def _enum(tipo: type[enum.StrEnum], nombre: str) -> Enum:
    """Guarda el valor como texto con una restricción CHECK (sin tipo ENUM nativo)."""
    return Enum(
        tipo,
        name=nombre,
        native_enum=False,
        create_constraint=True,
        length=30,
        values_callable=lambda miembros: [m.value for m in miembros],
    )


def _ahora() -> Mapped[datetime]:
    return mapped_column(DateTime(timezone=True), server_default=func.now())


# --- Autenticación y usuarios ---
class Rol(Base):
    __tablename__ = "rol"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[NombreRol] = mapped_column(_enum(NombreRol, "nombre_rol"), unique=True)


class Usuario(Base):
    __tablename__ = "usuario"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(150))
    correo: Mapped[str] = mapped_column(String(254), unique=True)
    contrasena_hash: Mapped[str] = mapped_column(String(255))
    rol_id: Mapped[int] = mapped_column(ForeignKey("rol.id", ondelete="RESTRICT"), index=True)
    estado: Mapped[EstadoUsuario] = mapped_column(
        _enum(EstadoUsuario, "estado_usuario"),
        default=EstadoUsuario.PENDIENTE_VERIFICACION,
        server_default=EstadoUsuario.PENDIENTE_VERIFICACION.value,
    )
    correo_verificado: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    fecha_creacion: Mapped[datetime] = _ahora()

    rol: Mapped[Rol] = relationship()


class TokenCuenta(Base):
    __tablename__ = "token_cuenta"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuario.id", ondelete="CASCADE"), index=True
    )
    tipo: Mapped[TipoToken] = mapped_column(_enum(TipoToken, "tipo_token"))
    token_hash: Mapped[str] = mapped_column(String(255), unique=True)
    fecha_vencimiento: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    usado: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")


# --- Candidatos ---
class Candidato(Base):
    __tablename__ = "candidato"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuario.id", ondelete="CASCADE"), unique=True
    )
    telefono: Mapped[str | None] = mapped_column(String(30))
    formacion: Mapped[str | None] = mapped_column(Text)
    experiencia: Mapped[str | None] = mapped_column(Text)
    certificaciones: Mapped[str | None] = mapped_column(Text)
    # Fecha en que se procesó la última hoja de vida (None: aún no ha cargado una).
    fecha_carga_hoja_de_vida: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    requiere_revision: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    fecha_ultima_actividad: Mapped[datetime] = _ahora()

    usuario: Mapped[Usuario] = relationship()


class Autorizacion(Base):
    """Prueba del consentimiento del candidato (Ley 1581 de 2012)."""

    __tablename__ = "autorizacion"

    id: Mapped[int] = mapped_column(primary_key=True)
    candidato_id: Mapped[int] = mapped_column(
        ForeignKey("candidato.id", ondelete="CASCADE"), index=True
    )
    fecha: Mapped[datetime] = _ahora()
    version_politica: Mapped[str] = mapped_column(String(20))


class Habilidad(Base):
    __tablename__ = "habilidad"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100), unique=True)


class HabilidadCandidato(Base):
    __tablename__ = "habilidad_candidato"
    __table_args__ = (UniqueConstraint("candidato_id", "habilidad_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    candidato_id: Mapped[int] = mapped_column(ForeignKey("candidato.id", ondelete="CASCADE"))
    habilidad_id: Mapped[int] = mapped_column(
        ForeignKey("habilidad.id", ondelete="CASCADE"), index=True
    )
    nivel: Mapped[str | None] = mapped_column(String(30))

    habilidad: Mapped[Habilidad] = relationship(lazy="joined")


# --- Vacantes ---
class Vacante(Base):
    __tablename__ = "vacante"

    id: Mapped[int] = mapped_column(primary_key=True)
    reclutador_id: Mapped[int] = mapped_column(
        ForeignKey("usuario.id", ondelete="RESTRICT"), index=True
    )
    cargo: Mapped[str] = mapped_column(String(150))
    descripcion: Mapped[str] = mapped_column(Text)
    formacion_requerida: Mapped[str | None] = mapped_column(Text)
    experiencia_requerida: Mapped[str | None] = mapped_column(Text)
    # Resumen de la oferta. Opcional: las vacantes anteriores no lo tienen.
    salario: Mapped[str | None] = mapped_column(String(100))
    tipo_contrato: Mapped[TipoContrato | None] = mapped_column(_enum(TipoContrato, "tipo_contrato"))
    jornada: Mapped[Jornada | None] = mapped_column(_enum(Jornada, "jornada"))
    modalidad: Mapped[Modalidad | None] = mapped_column(_enum(Modalidad, "modalidad"))
    estado: Mapped[EstadoVacante] = mapped_column(
        _enum(EstadoVacante, "estado_vacante"),
        default=EstadoVacante.BORRADOR,
        server_default=EstadoVacante.BORRADOR.value,
        index=True,
    )
    fecha_creacion: Mapped[datetime] = _ahora()
    # Textos de la oferta en español e inglés ({"es": {...}, "en": {...}}). Vacío si aún no
    # se ha traducido: se muestran los originales.
    traducciones: Mapped[dict | None] = mapped_column(JSONB(none_as_null=True))

    requisitos: Mapped[list["RequisitoVacante"]] = relationship(
        cascade="all, delete-orphan", lazy="selectin", order_by="RequisitoVacante.id"
    )


class RequisitoVacante(Base):
    __tablename__ = "requisito_vacante"
    __table_args__ = (UniqueConstraint("vacante_id", "habilidad_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    vacante_id: Mapped[int] = mapped_column(ForeignKey("vacante.id", ondelete="CASCADE"))
    habilidad_id: Mapped[int] = mapped_column(
        ForeignKey("habilidad.id", ondelete="CASCADE"), index=True
    )
    nivel: Mapped[str | None] = mapped_column(String(30))

    habilidad: Mapped[Habilidad] = relationship(lazy="joined")


# --- Postulaciones y análisis ---
class Postulacion(Base):
    __tablename__ = "postulacion"
    # Una sola postulación por candidato y vacante (RF-11, CP-09).
    __table_args__ = (UniqueConstraint("candidato_id", "vacante_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    candidato_id: Mapped[int] = mapped_column(ForeignKey("candidato.id", ondelete="CASCADE"))
    vacante_id: Mapped[int] = mapped_column(
        ForeignKey("vacante.id", ondelete="CASCADE"), index=True
    )
    estado: Mapped[EstadoPostulacion] = mapped_column(
        _enum(EstadoPostulacion, "estado_postulacion"),
        default=EstadoPostulacion.RECIBIDA,
        server_default=EstadoPostulacion.RECIBIDA.value,
    )
    fecha: Mapped[datetime] = _ahora()
    # Falso cuando el reclutador cambió el estado y el candidato no lo ha visto (RF-12).
    cambio_visto: Mapped[bool] = mapped_column(Boolean, default=True, server_default=true())
    fecha_cambio_estado: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Citación del candidato seleccionado, la misma del correo (RF-12). Vacía en los demás.
    citacion_direccion: Mapped[str | None] = mapped_column(String(200))
    citacion_fecha: Mapped[date | None] = mapped_column(Date)
    citacion_hora: Mapped[time | None] = mapped_column(Time)
    citacion_telefono: Mapped[str | None] = mapped_column(String(30))


class Analisis(Base):
    __tablename__ = "analisis"

    id: Mapped[int] = mapped_column(primary_key=True)
    postulacion_id: Mapped[int] = mapped_column(
        ForeignKey("postulacion.id", ondelete="CASCADE"), unique=True
    )
    nivel_coincidencia: Mapped[NivelCoincidencia | None] = mapped_column(
        _enum(NivelCoincidencia, "nivel_coincidencia")
    )
    resumen: Mapped[str | None] = mapped_column(Text)
    habilidades_detectadas: Mapped[list[str] | None] = mapped_column(JSONB)
    explicacion: Mapped[str | None] = mapped_column(Text)
    # Versión en inglés: {"resumen", "habilidades_detectadas", "explicacion"}.
    traduccion_en: Mapped[dict | None] = mapped_column(JSONB(none_as_null=True))
    estado: Mapped[EstadoAnalisis] = mapped_column(
        _enum(EstadoAnalisis, "estado_analisis"),
        default=EstadoAnalisis.PENDIENTE,
        server_default=EstadoAnalisis.PENDIENTE.value,
    )
    fecha_actualizacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


# --- Auditoría ---
class Auditoria(Base):
    """Registro de operaciones sobre datos de candidatos, sin datos personales."""

    __tablename__ = "auditoria"

    id: Mapped[int] = mapped_column(primary_key=True)
    # Si se elimina el usuario, el registro se conserva sin la referencia.
    usuario_id: Mapped[int | None] = mapped_column(
        ForeignKey("usuario.id", ondelete="SET NULL"), index=True
    )
    operacion: Mapped[str] = mapped_column(String(50))
    fecha: Mapped[datetime] = _ahora()
    elemento_afectado: Mapped[str] = mapped_column(String(100))
