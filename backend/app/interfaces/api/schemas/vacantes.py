"""Esquemas de vacantes (T10)."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.domain.vacancies.entities import Vacante


class RequisitoEntrada(BaseModel):
    habilidad: str = Field(min_length=1, max_length=100)
    nivel: str | None = Field(default=None, max_length=30)


class SolicitudVacante(BaseModel):
    cargo: str = Field(min_length=3, max_length=150)
    descripcion: str = Field(min_length=10, max_length=5000)
    formacion_requerida: str | None = Field(default=None, max_length=2000)
    experiencia_requerida: str | None = Field(default=None, max_length=2000)
    requisitos: list[RequisitoEntrada] = Field(default_factory=list, max_length=50)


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
        )
