"""Eliminación de la cuenta del candidato (T13: RF-10, RF-16, CP-13).

Borra al usuario y, en cascada, su perfil, autorización, habilidades, tokens,
postulaciones y análisis. Solo queda el registro de auditoría, sin datos personales
(Constitución 6). Se pide la contraseña actual como confirmación.
"""

import logging

from app.domain.audit.entities import Operacion, elemento
from app.domain.audit.ports import Auditor
from app.domain.candidates.ports import RepositorioCandidatos
from app.domain.users.errors import CredencialesInvalidas
from app.domain.users.ports import HasherContrasenas, RepositorioUsuarios

logger = logging.getLogger("perfilrapido.candidatos")


class ServicioCuentaCandidato:
    def __init__(
        self,
        usuarios: RepositorioUsuarios,
        candidatos: RepositorioCandidatos,
        hasher: HasherContrasenas,
        auditor: Auditor,
    ) -> None:
        self._usuarios = usuarios
        self._candidatos = candidatos
        self._hasher = hasher
        self._auditor = auditor

    def eliminar_cuenta(self, usuario_id: int, contrasena: str) -> None:
        if not self._hasher.verificar(
            self._usuarios.obtener_hash_contrasena(usuario_id), contrasena
        ):
            raise CredencialesInvalidas()
        perfil = self._candidatos.obtener_perfil(usuario_id)
        candidato_id = perfil.candidato_id if perfil else None

        self._candidatos.eliminar_cuenta(usuario_id)
        # Sin usuario_id: la cuenta ya no existe. El elemento identifica el registro borrado.
        self._auditor.registrar(
            None,
            Operacion.ELIMINACION,
            elemento("candidato", candidato_id)
            if candidato_id
            else elemento("usuario", usuario_id),
        )
        self._candidatos.confirmar()
        logger.info("Cuenta de candidato eliminada candidato_id=%s", candidato_id)
