"""Esquemas de vacantes (T10)."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.domain.vacancies.entities import Jornada, Modalidad, TipoContrato, Vacante


class RequisitoEntrada(BaseModel):
    habilidad: str = Field(min_length=1, max_length=100)
    nivel: str | None = Field(default=None, max_length=30)


class SolicitudVacante(BaseModel):
    cargo: str = Field(min_length=3, max_length=150)
    descripcion: str = Field(min_length=10, max_length=5000)
    formacion_requerida: str | None = Field(default=None, max_length=2000)
    experiencia_requerida: str | None = Field(default=None, max_length=2000)
    requisitos: list[RequisitoEntrada] = Field(default_factory=list, max_length=50)
    salario: str | None = Field(default=None, max_length=100)
    tipo_contrato: TipoContrato | None = None
    jornada: Jornada | None = None
    modalidad: Modalidad | None = None


class RequisitoSalida(BaseModel):
    habilidad: str
    nivel: str | None


class VacanteSalida(BaseModel):
    id: int
    cargo: str
    descripcion: str
    formacion_requerida: str | None
    experiencia_requerida: str | None
    estado: str
    fecha_creacion: datetime
    requisitos: list[RequisitoSalida]
    salario: str | None
    tipo_contrato: TipoContrato | None
    jornada: Jornada | None
    modalidad: Modalidad | None

    @classmethod
    def desde(cls, vacante: Vacante) -> "VacanteSalida":
        return cls(
            id=vacante.id,
            cargo=vacante.cargo,
            descripcion=vacante.descripcion,
            formacion_requerida=vacante.formacion_requerida,
            experiencia_requerida=vacante.experiencia_requerida,
            estado=vacante.estado.value,
            fecha_creacion=vacante.fecha_creacion,
            requisitos=[
                RequisitoSalida(habilidad=r.habilidad, nivel=r.nivel) for r in vacante.requisitos
            ],
            salario=vacante.salario,
            tipo_contrato=vacante.tipo_contrato,
            jornada=vacante.jornada,
            modalidad=vacante.modalidad,
        )


class VacanteDestacada(BaseModel):
    """Datos de la oferta que se muestran sin sesión en la página de inicio."""

    id: int
    cargo: str
    descripcion: str
    salario: str | None
    tipo_contrato: TipoContrato | None
    jornada: Jornada | None
    modalidad: Modalidad | None

    @classmethod
    def desde(cls, vacante: Vacante) -> "VacanteDestacada":
        return cls(
            id=vacante.id,
            cargo=vacante.cargo,
            descripcion=vacante.descripcion,
            salario=vacante.salario,
            tipo_contrato=vacante.tipo_contrato,
            jornada=vacante.jornada,
            modalidad=vacante.modalidad,
        )
