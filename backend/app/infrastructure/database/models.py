"""Modelos ORM del esquema de PerfilRápido (PROJECT_SPEC 1.2, sección 11).

Nombres de código en inglés (Constitución, sección 4). Equivalencias con la especificación:
Usuario=User, Rol=Role, TokenCuenta=AccountToken, Candidato=Candidate,
Autorización=DataConsent, Vacante=Vacancy, Habilidad=Skill,
HabilidadCandidato=CandidateSkill, RequisitoVacante=VacancyRequirement,
Postulación=JobApplication, Análisis=Analysis, Auditoría=AuditLog.

Reglas de privacidad reflejadas en el esquema:
- No hay columnas para atributos protegidos (Constitución 5.1) ni para la dirección.
- Contraseñas y tokens solo se guardan como hash.
- Al borrar un usuario se borran en cascada sus datos de candidato; la auditoría se
  conserva, pero solo con identificadores (sin datos personales).
"""

from datetime import datetime
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.base import Base

# --- Valores permitidos (se validan también en la base de datos) ---
ROLE_NAMES = ("admin", "recruiter", "candidate")
USER_STATUSES = ("pending_verification", "active", "inactive")
# "refresh" guarda los tokens de renovación para poder revocarlos (Constitución 6).
ACCOUNT_TOKEN_TYPES = ("email_verification", "password_reset", "refresh")
VACANCY_STATUSES = ("draft", "published", "closed")
APPLICATION_STATUSES = ("received", "in_review", "selected", "not_selected")
ANALYSIS_STATUSES = ("pending", "processing", "completed", "error")
MATCH_LEVELS = ("high", "medium", "low")
AUDIT_OPERATIONS = ("read", "create", "update", "delete")

JSON_TYPE = JSON().with_variant(JSONB(), "postgresql")


def _one_of(column: str, values: tuple[str, ...]) -> str:
    """Expresión SQL ``column IN (...)`` para una restricción CHECK."""
    allowed = ", ".join(f"'{value}'" for value in values)
    return f"{column} IN ({allowed})"


def _created_at() -> Mapped[datetime]:
    return mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


def _updated_at() -> Mapped[datetime]:
    return mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class Role(Base):
    """Rol fijo del sistema: administrador, reclutador o candidato (RF-05)."""

    __tablename__ = "roles"
    __table_args__ = (CheckConstraint(_one_of("name", ROLE_NAMES), name="name_valid"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)


class User(Base):
    """Cuenta de acceso de cualquier rol (RF-01 a RF-05)."""

    __tablename__ = "users"
    __table_args__ = (CheckConstraint(_one_of("status", USER_STATUSES), name="status_valid"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role_id: Mapped[int] = mapped_column(
        ForeignKey("roles.id", ondelete="RESTRICT"), nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default="pending_verification"
    )
    email_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false")
    created_at: Mapped[datetime] = _created_at()
    updated_at: Mapped[datetime] = _updated_at()

    role: Mapped[Role] = relationship()


class AccountToken(Base):
    """Token de un solo uso (verificación, recuperación) o de renovación; solo su hash."""

    __tablename__ = "account_tokens"
    __table_args__ = (CheckConstraint(_one_of("type", ACCOUNT_TOKEN_TYPES), name="type_valid"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    type: Mapped[str] = mapped_column(String(30), nullable=False)
    token_hash: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    used: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false")
    created_at: Mapped[datetime] = _created_at()


class Candidate(Base):
    """Perfil profesional del candidato, sin atributos protegidos (RF-09, RF-10)."""

    __tablename__ = "candidates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    phone: Mapped[str | None] = mapped_column(String(30))
    education: Mapped[str | None] = mapped_column(Text)
    experience: Mapped[str | None] = mapped_column(Text)
    certifications: Mapped[str | None] = mapped_column(Text)
    # Texto oculto o en blanco detectado en la hoja de vida (Constitución 5.2, RN-11).
    requires_review: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false")
    # Fecha en que se extrajo la hoja de vida; sin ella no puede postularse (RN-05).
    cv_processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Inicio de sesión, edición del perfil o postulación; controla el borrado (RF-16).
    last_activity_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    created_at: Mapped[datetime] = _created_at()
    updated_at: Mapped[datetime] = _updated_at()

    user: Mapped[User] = relationship()


class DataConsent(Base):
    """Autorización de tratamiento de datos (Ley 1581): fecha y versión de la política."""

    __tablename__ = "data_consents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    candidate_id: Mapped[int] = mapped_column(
        ForeignKey("candidates.id", ondelete="CASCADE"), index=True, nullable=False
    )
    accepted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    policy_version: Mapped[str] = mapped_column(String(20), nullable=False)


class Vacancy(Base):
    """Oferta laboral con estado borrador, publicada o cerrada (RF-06, RF-07)."""

    __tablename__ = "vacancies"
    __table_args__ = (CheckConstraint(_one_of("status", VACANCY_STATUSES), name="status_valid"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    recruiter_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    required_education: Mapped[str | None] = mapped_column(Text)
    required_experience: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="draft")
    created_at: Mapped[datetime] = _created_at()
    updated_at: Mapped[datetime] = _updated_at()


class Skill(Base):
    """Habilidad del catálogo compartido entre candidatos y vacantes."""

    __tablename__ = "skills"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)


class CandidateSkill(Base):
    """Habilidad detectada o corregida en el perfil de un candidato."""

    __tablename__ = "candidate_skills"

    candidate_id: Mapped[int] = mapped_column(
        ForeignKey("candidates.id", ondelete="CASCADE"), primary_key=True
    )
    skill_id: Mapped[int] = mapped_column(
        ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True
    )
    level: Mapped[str | None] = mapped_column(String(30))


class VacancyRequirement(Base):
    """Habilidad requerida por una vacante."""

    __tablename__ = "vacancy_requirements"

    vacancy_id: Mapped[int] = mapped_column(
        ForeignKey("vacancies.id", ondelete="CASCADE"), primary_key=True
    )
    skill_id: Mapped[int] = mapped_column(
        ForeignKey("skills.id", ondelete="RESTRICT"), primary_key=True
    )
    level: Mapped[str | None] = mapped_column(String(30))


class JobApplication(Base):
    """Postulación de un candidato a una vacante; única por par (RN-05)."""

    __tablename__ = "job_applications"
    __table_args__ = (
        UniqueConstraint(
            "candidate_id", "vacancy_id", name="uq_job_applications_candidate_vacancy"
        ),
        CheckConstraint(_one_of("status", APPLICATION_STATUSES), name="status_valid"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    candidate_id: Mapped[int] = mapped_column(
        ForeignKey("candidates.id", ondelete="CASCADE"), index=True, nullable=False
    )
    vacancy_id: Mapped[int] = mapped_column(
        ForeignKey("vacancies.id", ondelete="CASCADE"), index=True, nullable=False
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="received")
    created_at: Mapped[datetime] = _created_at()
    updated_at: Mapped[datetime] = _updated_at()


class Analysis(Base):
    """Resultado del análisis con IA de una postulación; solo lo ve el reclutador (RN-07)."""

    __tablename__ = "analyses"
    __table_args__ = (
        CheckConstraint(_one_of("status", ANALYSIS_STATUSES), name="status_valid"),
        CheckConstraint(
            "match_level IS NULL OR " + _one_of("match_level", MATCH_LEVELS),
            name="match_level_valid",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_application_id: Mapped[int] = mapped_column(
        ForeignKey("job_applications.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="pending")
    match_level: Mapped[str | None] = mapped_column(String(10))
    summary: Mapped[str | None] = mapped_column(Text)
    detected_skills: Mapped[list[Any] | None] = mapped_column(JSON_TYPE)
    explanation: Mapped[str | None] = mapped_column(Text)
    # Código del error para el reintento; nunca el mensaje del proveedor.
    error_code: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime] = _created_at()
    updated_at: Mapped[datetime] = _updated_at()


class AuditLog(Base):
    """Registro de operaciones sobre datos de candidatos (RF-17), sin datos personales."""

    __tablename__ = "audit_logs"
    __table_args__ = (
        CheckConstraint(_one_of("operation", AUDIT_OPERATIONS), name="operation_valid"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    actor_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    operation: Mapped[str] = mapped_column(String(10), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False)
    entity_id: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True, nullable=False
    )
