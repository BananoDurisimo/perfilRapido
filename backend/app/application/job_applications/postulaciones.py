"""Casos de uso de postulaciones (T15: RF-11, RF-12 y RF-15).

- Postularse: hoja de vida procesada, vacante publicada y una sola postulación por
  vacante (CP-09). Actualiza la actividad del candidato.
- El candidato ve sus postulaciones sin análisis y solo las suyas (CP-10), con aviso de
  las que cambiaron de estado y todavía no ha visto.
- El reclutador lista las postulaciones de sus vacantes y cambia el estado (CP-12:
  el candidato no puede).
- Al pasar a seleccionada o no seleccionada, el candidato recibe un correo. Si no se
  puede enviar, el estado no cambia y el reclutador lo intenta de nuevo. La citación del
  seleccionado se guarda para que la consulte también en «Mis postulaciones».
- Cada creación, consulta del reclutador y cambio de estado queda en auditoría.
"""

import logging
from datetime import datetime, timedelta, timezone

from app.domain.audit.entities import Operacion, elemento
from app.domain.audit.ports import Auditor
from app.domain.candidates.ports import RepositorioCandidatos
from app.domain.errors import AccesoDenegado
from app.domain.job_applications.entities import (
    MAXIMO_POR_PAGINA,
    DetallePostulacion,
    Encuentro,
    EstadoPostulacion,
    Postulacion,
    PostulacionDelCandidato,
    PostulacionParaReclutador,
    ResumenReclutador,
)
from app.domain.job_applications.errors import (
    CorreoDeEstadoNoEnviado,
    EncuentroEnElPasado,
    EncuentroRequerido,
    PostulacionNoEncontrada,
    SinHojaDeVida,
    VacanteNoPublicada,
)
from app.domain.job_applications.ports import NotificadorDecision, RepositorioPostulaciones
from app.domain.users.errors import ErrorServicioCorreo
from app.domain.users.ports import Reloj
from app.domain.vacancies.errors import VacanteNoEncontrada
from app.domain.vacancies.ports import RepositorioVacantes

logger = logging.getLogger("perfilrapido.postulaciones")

# Las citas se escriben en hora de Colombia (UTC-5 todo el año).
ZONA_HORARIA = timezone(timedelta(hours=-5))


class ServicioPostulaciones:
    def __init__(
        self,
        postulaciones: RepositorioPostulaciones,
        candidatos: RepositorioCandidatos,
        vacantes: RepositorioVacantes,
        auditor: Auditor,
        reloj: Reloj,
        notificador: NotificadorDecision,
        enlace_postulaciones: str,
    ) -> None:
        self._postulaciones = postulaciones
        self._candidatos = candidatos
        self._vacantes = vacantes
        self._auditor = auditor
        self._reloj = reloj
        self._notificador = notificador
        self._enlace = enlace_postulaciones

    # --- Candidato ---
    def postularse(self, usuario_id: int, vacante_id: int) -> Postulacion:
        perfil = self._candidatos.obtener_perfil(usuario_id)
        if perfil is None or not perfil.tiene_hoja_de_vida:
            raise SinHojaDeVida()
        vacante = self._vacantes.obtener(vacante_id)
        if vacante is None:
            raise VacanteNoEncontrada()
        if not vacante.visible_para_candidatos():
            raise VacanteNoPublicada()

        postulacion = self._postulaciones.crear(perfil.candidato_id, vacante_id)
        self._postulaciones.registrar_actividad(perfil.candidato_id, self._reloj.ahora())
        self._auditor.registrar(
            usuario_id, Operacion.CREACION, elemento("postulacion", postulacion.id)
        )
        self._postulaciones.confirmar()
        logger.info("Postulación creada postulacion_id=%s vacante=%s", postulacion.id, vacante_id)
        return postulacion

    def listar_del_candidato(self, usuario_id: int) -> list[PostulacionDelCandidato]:
        perfil = self._candidatos.obtener_perfil(usuario_id)
        return self._postulaciones.listar_del_candidato(perfil.candidato_id) if perfil else []

    def contar_novedades(self, usuario_id: int) -> int:
        perfil = self._candidatos.obtener_perfil(usuario_id)
        return self._postulaciones.contar_novedades(perfil.candidato_id) if perfil else 0

    def marcar_novedades_vistas(self, usuario_id: int, ids: list[int]) -> None:
        """Se marcan solo las que se mostraron: un cambio posterior vuelve a avisar."""
        perfil = self._candidatos.obtener_perfil(usuario_id)
        if perfil is not None and ids:
            self._postulaciones.marcar_novedades_vistas(perfil.candidato_id, ids)
            self._postulaciones.confirmar()

    def obtener_del_candidato(
        self, usuario_id: int, postulacion_id: int
    ) -> PostulacionDelCandidato:
        postulacion = self._postulaciones.obtener(postulacion_id)
        if postulacion is None:
            raise PostulacionNoEncontrada()
        perfil = self._candidatos.obtener_perfil(usuario_id)
        if perfil is None or postulacion.candidato_id != perfil.candidato_id:
            raise AccesoDenegado()  # CP-10: postulación de otro candidato.
        return next(
            p
            for p in self._postulaciones.listar_del_candidato(perfil.candidato_id)
            if p.id == postulacion_id
        )

    # --- Reclutador ---
    def listar_de_vacante(
        self,
        reclutador_id: int,
        vacante_id: int,
        estado: EstadoPostulacion | None = None,
        limite: int = MAXIMO_POR_PAGINA,
        desplazamiento: int = 0,
    ) -> list[PostulacionParaReclutador]:
        self._exigir_vacante_propia(reclutador_id, vacante_id)
        postulaciones = self._postulaciones.listar_de_vacante(
            vacante_id, estado, limite, desplazamiento
        )
        self._auditor.registrar(
            reclutador_id, Operacion.CONSULTA, elemento("vacante_postulaciones", vacante_id)
        )
        self._postulaciones.confirmar()
        return postulaciones

    def listar_de_reclutador(
        self, reclutador_id: int, limite: int = MAXIMO_POR_PAGINA, desplazamiento: int = 0
    ) -> list[PostulacionParaReclutador]:
        """Postulaciones de todas sus vacantes. La consulta queda auditada."""
        postulaciones = self._postulaciones.listar_de_reclutador(
            reclutador_id, limite, desplazamiento
        )
        self._auditor.registrar(
            reclutador_id,
            Operacion.CONSULTA,
            elemento("reclutador_postulaciones", reclutador_id),
        )
        self._postulaciones.confirmar()
        return postulaciones

    def cambiar_estado(
        self,
        reclutador_id: int,
        postulacion_id: int,
        estado: EstadoPostulacion,
        encuentro: Encuentro | None = None,
    ) -> Postulacion:
        # Se bloquea la fila: un doble clic espera al primero y ve que el estado ya cambió.
        postulacion = self.obtener_para_reclutador(reclutador_id, postulacion_id, bloquear=True)
        if estado == postulacion.estado:
            return postulacion  # Guardar el mismo estado no es una novedad para el candidato.
        self._notificar(postulacion.id, estado, encuentro)
        citacion = encuentro if estado == EstadoPostulacion.SELECCIONADA else None
        self._postulaciones.cambiar_estado(postulacion.id, estado, self._reloj.ahora(), citacion)
        self._auditor.registrar(
            reclutador_id, Operacion.MODIFICACION, elemento("postulacion", postulacion.id)
        )
        self._postulaciones.confirmar()
        logger.info("Postulación postulacion_id=%s pasa a %s", postulacion.id, estado)
        return self._postulaciones.obtener(postulacion.id)

    def _notificar(
        self, postulacion_id: int, estado: EstadoPostulacion, encuentro: Encuentro | None
    ) -> None:
        """Avisa al candidato la decisión. Se envía antes de guardar: si falla, nada cambia."""
        if estado not in (EstadoPostulacion.SELECCIONADA, EstadoPostulacion.NO_SELECCIONADA):
            return
        if estado == EstadoPostulacion.SELECCIONADA:
            if encuentro is None:
                raise EncuentroRequerido()
            cita = datetime.combine(encuentro.fecha, encuentro.hora, ZONA_HORARIA)
            if cita <= self._reloj.ahora():
                raise EncuentroEnElPasado()
        detalle = self._postulaciones.detalle(postulacion_id)
        destino = (detalle.nombre_candidato, detalle.correo_candidato, detalle.cargo)
        try:
            if estado == EstadoPostulacion.SELECCIONADA:
                self._notificador.enviar_seleccionado(*destino, encuentro, self._enlace)
            else:
                self._notificador.enviar_no_seleccionado(*destino, self._enlace)
        except ErrorServicioCorreo as exc:
            logger.warning("Correo de decisión no enviado postulacion_id=%s", postulacion_id)
            raise CorreoDeEstadoNoEnviado() from exc

    def obtener_para_reclutador(
        self, reclutador_id: int, postulacion_id: int, bloquear: bool = False
    ) -> Postulacion:
        postulacion = self._postulaciones.obtener(postulacion_id, bloquear)
        if postulacion is None:
            raise PostulacionNoEncontrada()
        self._exigir_vacante_propia(reclutador_id, postulacion.vacante_id)
        return postulacion

    def resumen(self, reclutador_id: int) -> ResumenReclutador:
        """Conteos de sus vacantes, postulaciones y análisis (dashboard, T23)."""
        return self._postulaciones.resumen_de_reclutador(reclutador_id)

    def detalle_para_reclutador(
        self, reclutador_id: int, postulacion_id: int
    ) -> DetallePostulacion:
        """Perfil y análisis de la postulación. La consulta del perfil queda auditada (CP-14)."""
        postulacion = self.obtener_para_reclutador(reclutador_id, postulacion_id)
        detalle = self._postulaciones.detalle(postulacion.id)
        self._auditor.registrar(
            reclutador_id, Operacion.CONSULTA, elemento("candidato", postulacion.candidato_id)
        )
        self._postulaciones.confirmar()
        return detalle

    def _exigir_vacante_propia(self, reclutador_id: int, vacante_id: int) -> None:
        vacante = self._vacantes.obtener(vacante_id)
        if vacante is None or vacante.reclutador_id != reclutador_id:
            raise VacanteNoEncontrada()
