"""Detección del tipo real de archivo con `filetype` (firma del contenido, T11)."""

import filetype

from app.domain.candidates.entities import TipoDocumento

_POR_EXTENSION = {"pdf": TipoDocumento.PDF, "docx": TipoDocumento.DOCX}


class DetectorFiletype:
    def detectar(self, contenido: bytes) -> TipoDocumento | None:
        tipo = filetype.guess(contenido)
        return _POR_EXTENSION.get(tipo.extension) if tipo else None
