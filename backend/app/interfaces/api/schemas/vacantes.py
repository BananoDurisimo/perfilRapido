"""Esquemas de vacantes (T10)."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.domain.vacancies.entities import (
    Jornada,
    Modalidad,
    TextosVacante,
    TipoContrato,
    Vacante,
)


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


class TextosSalida(BaseModel):
    """Los textos de la oferta en un idioma."""

    cargo: str
    descripcion: str
    formacion_requerida: str | None
    experiencia_requerida: str | None
    salario: str | None
    requisitos: list[RequisitoSalida]

    @classmethod
    def desde(cls, textos: TextosVacante) -> "TextosSalida":
        return cls(
            cargo=textos.cargo,
            descripcion=textos.descripcion,
            formacion_requerida=textos.formacion_requerida,
            experiencia_requerida=textos.experiencia_requerida,
            salario=textos.salario,
            requisitos=[
                RequisitoSalida(habilidad=r.habilidad, nivel=r.nivel) for r in textos.requisitos
            ],
        )


class TextosDestacada(BaseModel):
    cargo: str
    descripcion: str
    salario: str | None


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
    # Textos en cada idioma; sin traducir se usan los originales de arriba.
    traducciones: dict[str, TextosSalida] | None = None
    # Solo en el listado del candidato: se parece a su perfil.
    recomendada: bool = False

    @classmethod
    def desde(cls, vacante: Vacante, recomendada: bool = False) -> "VacanteSalida":
        traducciones = vacante.traducciones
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
            traducciones=(
                {idioma: TextosSalida.desde(t) for idioma, t in traducciones.items()}
                if traducciones
                else None
            ),
            recomendada=recomendada,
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
    traducciones: dict[str, TextosDestacada] | None = None

    @classmethod
    def desde(cls, vacante: Vacante) -> "VacanteDestacada":
        traducciones = vacante.traducciones
        return cls(
            id=vacante.id,
            cargo=vacante.cargo,
            descripcion=vacante.descripcion,
            salario=vacante.salario,
            tipo_contrato=vacante.tipo_contrato,
            jornada=vacante.jornada,
            modalidad=vacante.modalidad,
            traducciones=(
                {
                    idioma: TextosDestacada(
                        cargo=t.cargo, descripcion=t.descripcion, salario=t.salario
                    )
                    for idioma, t in traducciones.items()
                }
                if traducciones
                else None
            ),
        )
