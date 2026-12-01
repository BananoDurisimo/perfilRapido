"""Pruebas del borrado por inactividad (T18: RF-16)."""

from dataclasses import dataclass, field
from datetime import timedelta

from app.application.audit.borrado_inactividad import (
    PERIODO_INACTIVIDAD,
    CandidatoInactivo,
    ServicioBorradoInactividad,
)
from app.domain.audit.entities import Operacion
from tests.dobles import AHORA, RelojFijo
from tests.unit.test_perfil import AuditorEnMemoria


@dataclass
class RepositorioInactivosEnMemoria:
    # usuario_id -> (candidato_id, fecha_ultima_actividad)
    candidatos: dict[int, tuple[int, object]] = field(default_factory=dict)
    confirmado: bool = False

    def candidatos_inactivos(self, limite):
        return [
            CandidatoInactivo(candidato_id, usuario_id)
            for usuario_id, (candidato_id, actividad) in self.candidatos.items()
            if actividad < limite
        ]

    def eliminar_usuario(self, usuario_id):
        del self.candidatos[usuario_id]

    def confirmar(self):
        self.confirmado = True


def test_borra_solo_a_quienes_superan_12_meses_y_lo_audita():
    repo = RepositorioInactivosEnMemoria(
        {
            1: (101, AHORA - PERIODO_INACTIVIDAD - timedelta(days=1)),  # Inactivo.
            2: (102, AHORA - PERIODO_INACTIVIDAD + timedelta(days=1)),  # Aún activo.
            3: (103, AHORA - timedelta(days=2)),
        }
    )
    auditor = AuditorEnMemoria()

    borrados = ServicioBorradoInactividad(repo, auditor, RelojFijo()).ejecutar()

    assert borrados == 1
    assert set(repo.candidatos) == {2, 3}
    assert auditor.registros == [(None, Operacion.ELIMINACION_POR_INACTIVIDAD, "candidato:101")]
    assert repo.confirmado


def test_sin_inactivos_no_borra_nada():
    repo = RepositorioInactivosEnMemoria({1: (101, AHORA)})

    assert ServicioBorradoInactividad(repo, AuditorEnMemoria(), RelojFijo()).ejecutar() == 0
    assert set(repo.candidatos) == {1}
