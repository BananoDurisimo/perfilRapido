"""Repositorio de vacantes con SQLAlchemy (T10)."""

from sqlalchemy import delete, or_, select, update
from sqlalchemy.orm import Session

from app.domain.vacancies.entities import (
    DatosVacante,
    EstadoVacante,
    Requisito,
    TextosVacante,
    Vacante,
)
from app.infrastructure.database import models


def _textos_a_json(textos: TextosVacante) -> dict:
    return {
        "cargo": textos.cargo,
        "descripcion": textos.descripcion,
        "formacion_requerida": textos.formacion_requerida,
        "experiencia_requerida": textos.experiencia_requerida,
        "salario": textos.salario,
        "requisitos": [{"habilidad": r.habilidad, "nivel": r.nivel} for r in textos.requisitos],
    }


def _textos_desde_json(datos: dict) -> TextosVacante:
    return TextosVacante(
        cargo=datos["cargo"],
        descripcion=datos["descripcion"],
        formacion_requerida=datos.get("formacion_requerida"),
        experiencia_requerida=datos.get("experiencia_requerida"),
        salario=datos.get("salario"),
        requisitos=[Requisito(r["habilidad"], r.get("nivel")) for r in datos.get("requisitos", [])],
    )


def cargo_por_idioma(traducciones: dict | None) -> dict[str, str] | None:
    """El cargo en cada idioma, a partir de la columna traducciones."""
    return {i: t["cargo"] for i, t in traducciones.items()} if traducciones else None


def _a_entidad(fila: models.Vacante) -> Vacante:
    return Vacante(
        id=fila.id,
        reclutador_id=fila.reclutador_id,
        cargo=fila.cargo,
        descripcion=fila.descripcion,
        formacion_requerida=fila.formacion_requerida,
        experiencia_requerida=fila.experiencia_requerida,
        estado=fila.estado,
        fecha_creacion=fila.fecha_creacion,
        requisitos=[Requisito(r.habilidad.nombre, r.nivel) for r in fila.requisitos],
        salario=fila.salario,
        tipo_contrato=fila.tipo_contrato,
        jornada=fila.jornada,
        modalidad=fila.modalidad,
        traducciones=(
            {idioma: _textos_desde_json(t) for idioma, t in fila.traducciones.items()}
            if fila.traducciones
            else None
        ),
    )


def _escapar_like(texto: str) -> str:
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class RepositorioVacantesSQL:
    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def crear(self, reclutador_id: int, datos: DatosVacante) -> Vacante:
        fila = models.Vacante(reclutador_id=reclutador_id, estado=EstadoVacante.BORRADOR)
        self._asignar(fila, datos)
        self._sesion.add(fila)
        self._sesion.flush()
        self._sesion.refresh(fila)
        return _a_entidad(fila)

    def obtener(self, vacante_id: int) -> Vacante | None:
        fila = self._sesion.get(models.Vacante, vacante_id)
        return _a_entidad(fila) if fila else None

    def actualizar(self, vacante_id: int, datos: DatosVacante) -> None:
        fila = self._sesion.get(models.Vacante, vacante_id)
        anteriores = _a_entidad(fila).textos
        fila.requisitos.clear()
        self._sesion.flush()
        self._asignar(fila, datos)
        if _a_entidad(fila).textos != anteriores:
            fila.traducciones = None
        self._sesion.flush()

    def cambiar_estado(self, vacante_id: int, estado: EstadoVacante) -> None:
        self._sesion.execute(
            update(models.Vacante).where(models.Vacante.id == vacante_id).values(estado=estado)
        )

    def eliminar(self, vacante_id: int) -> None:
        self._sesion.execute(delete(models.Vacante).where(models.Vacante.id == vacante_id))

    def listar_de_reclutador(
        self, reclutador_id: int, estado: EstadoVacante | None = None
    ) -> list[Vacante]:
        consulta = (
            select(models.Vacante)
            .where(models.Vacante.reclutador_id == reclutador_id)
            .order_by(models.Vacante.fecha_creacion.desc(), models.Vacante.id.desc())
        )
        if estado is not None:
            consulta = consulta.where(models.Vacante.estado == estado)
        return [_a_entidad(f) for f in self._sesion.scalars(consulta)]

    def buscar_publicadas(
        self, palabra_clave: str | None = None, limite: int | None = None
    ) -> list[Vacante]:
        consulta = (
            select(models.Vacante)
            .where(models.Vacante.estado == EstadoVacante.PUBLICADA)
            .order_by(models.Vacante.fecha_creacion.desc(), models.Vacante.id.desc())
        )
        if palabra_clave:
            patron = f"%{_escapar_like(palabra_clave)}%"
            con_habilidad = (
                select(models.RequisitoVacante.vacante_id)
                .join(models.Habilidad)
                .where(models.Habilidad.nombre.ilike(patron, escape="\\"))
            )
            consulta = consulta.where(
                or_(
                    models.Vacante.cargo.ilike(patron, escape="\\"),
                    models.Vacante.descripcion.ilike(patron, escape="\\"),
                    models.Vacante.formacion_requerida.ilike(patron, escape="\\"),
                    models.Vacante.experiencia_requerida.ilike(patron, escape="\\"),
                    models.Vacante.id.in_(con_habilidad),
                )
            )
        if limite is not None:
            consulta = consulta.limit(limite)
        return [_a_entidad(f) for f in self._sesion.scalars(consulta)]

    def guardar_traducciones(self, vacante_id: int, traducciones: dict[str, TextosVacante]) -> None:
        self._sesion.execute(
            update(models.Vacante)
            .where(models.Vacante.id == vacante_id)
            .values(traducciones={i: _textos_a_json(t) for i, t in traducciones.items()})
        )

    def publicadas_sin_traducir(self, limite: int) -> list[int]:
        return list(
            self._sesion.scalars(
                select(models.Vacante.id)
                .where(
                    models.Vacante.estado == EstadoVacante.PUBLICADA,
                    models.Vacante.traducciones.is_(None),
                )
                .order_by(models.Vacante.fecha_creacion.desc(), models.Vacante.id.desc())
                .limit(limite)
            )
        )

    def confirmar(self) -> None:
        self._sesion.commit()

    def _asignar(self, fila: models.Vacante, datos: DatosVacante) -> None:
        fila.cargo = datos.cargo
        fila.descripcion = datos.descripcion
        fila.formacion_requerida = datos.formacion_requerida
        fila.experiencia_requerida = datos.experiencia_requerida
        fila.salario = datos.salario
        fila.tipo_contrato = datos.tipo_contrato
        fila.jornada = datos.jornada
        fila.modalidad = datos.modalidad
        fila.requisitos = [
            models.RequisitoVacante(habilidad=self._habilidad(r.habilidad), nivel=r.nivel)
            for r in datos.requisitos
        ]

    def _habilidad(self, nombre: str) -> models.Habilidad:
        """Busca la habilidad por nombre o la crea (catálogo compartido)."""
        habilidad = self._sesion.scalar(
            select(models.Habilidad).where(models.Habilidad.nombre == nombre)
        )
        if habilidad is None:
            habilidad = models.Habilidad(nombre=nombre)
            self._sesion.add(habilidad)
            self._sesion.flush()
        return habilidad
