"""Envío de correos simulado en un archivo, para pruebas de extremo a extremo (T26).

Se activa con `CORREO_SIMULADO_ARCHIVO=/ruta/correos.jsonl`: cada correo se agrega como
una línea JSON con tipo, destinatario y enlace, para que la prueba lea el enlace de
verificación. Nunca debe usarse en producción.
"""

import json
import threading
from pathlib import Path


class EnviadorArchivo:
    def __init__(self, ruta: str) -> None:
        self._ruta = Path(ruta)
        self._candado = threading.Lock()

    def _guardar(self, tipo: str, correo: str, enlace: str) -> None:
        linea = json.dumps({"tipo": tipo, "correo": correo, "enlace": enlace}, ensure_ascii=False)
        with self._candado, self._ruta.open("a", encoding="utf-8") as archivo:
            archivo.write(linea + "\n")

    def enviar_verificacion(self, nombre: str, correo: str, enlace: str) -> None:
        self._guardar("verificacion", correo, enlace)

    def enviar_recuperacion(self, nombre: str, correo: str, enlace: str) -> None:
        self._guardar("recuperacion", correo, enlace)
