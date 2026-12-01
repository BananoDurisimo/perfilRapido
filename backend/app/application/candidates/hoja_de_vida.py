"""Carga y validación de la hoja de vida (T11: RF-08, RN-02).

Valida en este orden: tamaño (máximo 5 MB), que no esté vacía, tipo real por el
contenido (PDF o DOCX) y que la extensión del nombre coincida con ese tipo, para
rechazar archivos renombrados. El archivo nunca se escribe en disco.
"""

from pathlib import PurePath

from app.domain.candidates.entities import (
    EXTENSIONES,
    TAMANO_MAXIMO_BYTES,
    ArchivoHojaDeVida,
)
from app.domain.candidates.errors import ArchivoDemasiadoGrande, ArchivoNoPermitido
from app.domain.candidates.ports import DetectorTipoArchivo


class ValidadorHojaDeVida:
    def __init__(self, detector: DetectorTipoArchivo) -> None:
        self._detector = detector

    def validar(self, nombre: str, contenido: bytes) -> ArchivoHojaDeVida:
        if len(contenido) > TAMANO_MAXIMO_BYTES:
            raise ArchivoDemasiadoGrande()
        if not contenido:
            raise ArchivoNoPermitido("El archivo está vacío.")

        tipo = self._detector.detectar(contenido)
        if tipo is None:
            raise ArchivoNoPermitido()

        extension = PurePath(nombre).suffix.lower()
        if extension != EXTENSIONES[tipo]:
            raise ArchivoNoPermitido(
                "La extensión del archivo no coincide con su contenido. "
                "Cargue el PDF o DOCX original."
            )
        return ArchivoHojaDeVida(nombre=PurePath(nombre).name, contenido=contenido, tipo=tipo)
