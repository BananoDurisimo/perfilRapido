"""Casos de uso de vacantes (T10: RF-06 y RF-07).

- El reclutador gestiona sus propias vacantes: crear (borrador), modificar, publicar,
  cerrar y eliminar (solo borradores).
- El candidato lista y busca las publicadas y ve su detalle. Si ya cargó su hoja de
  vida, las ofertas más afines a su perfil van primero.
- La página de inicio muestra, sin sesión, las publicadas más recientes.
"""

import logging

from app.domain.candidates.ports import RepositorioCandidatos
from app.domain.vacancies.afinidad import ordenar_por_perfil
from app.domain.vacancies.entities import (
    MAXIMO_DESTACADAS,
    DatosVacante,
    EstadoVacante,
    Vacante,
    normalizar_requisitos,
)
from app.domain.vacancies.errors import TransicionNoPermitida, VacanteNoEncontrada
from app.domain.vacancies.ports import RepositorioVacantes

logger = logging.getLogger("perfilrapido.vacantes")


def _limpiar(datos: DatosVacante) -> DatosVacante:
    def texto(valor: str | None) -> str | None:
        return valor.strip() or None if valor else None

    return DatosVacante(
        cargo=datos.cargo.strip(),
        descripcion=datos.descripcion.strip(),
        formacion_requerida=texto(datos.formacion_requerida),
        experiencia_requerida=texto(datos.experiencia_requerida),
        requisitos=normalizar_requisitos(datos.requisitos),
        salario=texto(datos.salario),
        tipo_contrato=datos.tipo_contrato,
        jornada=datos.jornada,
        modalidad=datos.modalidad,
    )


class ServicioVacantes:
    def __init__(
        self, repositorio: RepositorioVacantes, candidatos: RepositorioCandidatos | None = None
    ) -> None:
        self._repo = repositorio
        self._candidatos = candidatos

    # --- Reclutador ---
    def crear(self, reclutador_id: int, datos: DatosVacante) -> Vacante:
        vacante = self._repo.crear(reclutador_id, _limpiar(datos))
        self._repo.confirmar()
        logger.info("Vacante creada vacante_id=%s reclutador=%s", vacante.id, reclutador_id)
        return vacante

    def listar_del_reclutador(
        self, reclutador_id: int, estado: EstadoVacante | None = None
    ) -> list[Vacante]:
        return self._repo.listar_de_reclutador(reclutador_id, estado)

    def obtener_del_reclutador(self, reclutador_id: int, vacante_id: int) -> Vacante:
        vacante = self._repo.obtener(vacante_id)
        if vacante is None or vacante.reclutador_id != reclutador_id:
            raise VacanteNoEncontrada()
        return vacante

    def modificar(self, reclutador_id: int, vacante_id: int, datos: DatosVacante) -> Vacante:
        vacante = self.obtener_del_reclutador(reclutador_id, vacante_id)
        if not vacante.puede_modificarse():
            raise TransicionNoPermitida("Una vacante cerrada no se modifica; publíquela de nuevo.")
        self._repo.actualizar(vacante.id, _limpiar(datos))
        self._repo.confirmar()
        return self.obtener_del_reclutador(reclutador_id, vacante_id)

    def publicar(self, reclutador_id: int, vacante_id: int) -> Vacante:
        vacante = self.obtener_del_reclutador(reclutador_id, vacante_id)
        if not vacante.puede_publicarse():
            raise TransicionNoPermitida("La vacante ya está publicada.")
        return self._cambiar_estado(vacante, EstadoVacante.PUBLICADA)

    def cerrar(self, reclutador_id: int, vacante_id: int) -> Vacante:
        vacante = self.obtener_del_reclutador(reclutador_id, vacante_id)
        if not vacante.puede_cerrarse():
            raise TransicionNoPermitida("Solo se cierra una vacante publicada.")
        return self._cambiar_estado(vacante, EstadoVacante.CERRADA)

    def eliminar(self, reclutador_id: int, vacante_id: int) -> None:
        vacante = self.obtener_del_reclutador(reclutador_id, vacante_id)
        if not vacante.puede_eliminarse():
            raise TransicionNoPermitida(
                "Solo se eliminan borradores. Una vacante publicada se cierra para "
                "conservar sus postulaciones."
            )
        self._repo.eliminar(vacante.id)
        self._repo.confirmar()
        logger.info("Vacante eliminada vacante_id=%s", vacante.id)

    # --- Candidato ---
    def buscar_publicadas(self, palabra_clave: str | None = None) -> list[Vacante]:
        palabra = palabra_clave.strip() if palabra_clave else None
        return self._repo.buscar_publicadas(palabra or None)

    def buscar_para_usuario(
        self, usuario_id: int, palabra_clave: str | None = None
    ) -> list[tuple[Vacante, bool]]:
        """Publicadas con la marca de recomendada; las más afines al perfil van primero."""
        perfil = self._candidatos.obtener_perfil(usuario_id) if self._candidatos else None
        datos = perfil.datos if perfil is not None and perfil.tiene_hoja_de_vida else None
        return ordenar_por_perfil(self.buscar_publicadas(palabra_clave), datos)

    def obtener_publicada(self, vacante_id: int) -> Vacante:
        vacante = self._repo.obtener(vacante_id)
        if vacante is None or not vacante.visible_para_candidatos():
            raise VacanteNoEncontrada()
        return vacante

    # --- Página de inicio (sin sesión) ---
    def listar_destacadas(self) -> list[Vacante]:
        return self._repo.buscar_publicadas(limite=MAXIMO_DESTACADAS)

    def _cambiar_estado(self, vacante: Vacante, estado: EstadoVacante) -> Vacante:
        self._repo.cambiar_estado(vacante.id, estado)
        self._repo.confirmar()
        logger.info("Vacante vacante_id=%s pasa a %s", vacante.id, estado)
        vacante.estado = estado
        return vacante
