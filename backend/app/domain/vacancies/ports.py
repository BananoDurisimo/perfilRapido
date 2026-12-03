"""Puertos del módulo de vacantes."""

from typing import Protocol

from app.domain.vacancies.entities import DatosVacante, EstadoVacante, TextosVacante, Vacante


class RepositorioVacantes(Protocol):
    def crear(self, reclutador_id: int, datos: DatosVacante) -> Vacante: ...

    def obtener(self, vacante_id: int) -> Vacante | None: ...

    def actualizar(self, vacante_id: int, datos: DatosVacante) -> None:
        """Reemplaza los datos y los requisitos. Si cambia algún texto, descarta las
        traducciones, que ya no corresponden."""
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

    def guardar_traducciones(
        self, vacante_id: int, traducciones: dict[str, TextosVacante]
    ) -> None: ...

    def publicadas_sin_traducir(self, limite: int) -> list[int]:
        """Ids de vacantes publicadas sin traducciones, de la más reciente a la más antigua."""
        ...

    def confirmar(self) -> None: ...


class TraductorVacantes(Protocol):
    def traducir_vacante(self, textos: TextosVacante) -> dict[str, TextosVacante]:
        """Devuelve los textos en español e inglés, sea cual sea el idioma original.

        Lanza ErrorProveedorIA o RespuestaIAInvalida.
        """
        ...
