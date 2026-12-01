"""Puertos del módulo de candidatos."""

from typing import Protocol

from app.domain.candidates.entities import TipoDocumento


class DetectorTipoArchivo(Protocol):
    def detectar(self, contenido: bytes) -> TipoDocumento | None:
        """Tipo real según el contenido (firma del archivo); None si no es PDF ni DOCX."""
        ...
