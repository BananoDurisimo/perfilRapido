"""Puertos del módulo de vacantes."""

from typing import Protocol

from app.domain.vacancies.entities import DatosVacante, EstadoVacante, Vacante


class RepositorioVacantes(Protocol):
    def crear(self, reclutador_id: int, datos: DatosVacante) -> Vacante: ...

    def obtener(self, vacante_id: int) -> Vacante | None: ...

    def actualizar(self, vacante_id: int, datos: DatosVacante) -> None:
        """Reemplaza los datos y los requisitos."""
        ...

    def cambiar_estado(self, vacante_id: int, estado: EstadoVacante) -> None: ...

    def eliminar(self, vacante_id: int) -> None: ...

    def listar_de_reclutador(
        self, reclutador_id: int, estado: EstadoVacante | None = None
    ) -> list[Vacante]: ...

    def buscar_publicadas(
        self, palabra_clave: str | None = None, limite: int | None = None
    ) -> list[Vacante]:
        """Vacantes publicadas cuyo cargo, descripción, formación, experiencia o
        habilidades contienen la palabra clave (sin distinguir mayúsculas), de la más
        reciente a la más antigua."""
        ...

    def confirmar(self) -> None: ...
