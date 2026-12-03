"""Envío de correos simulado en un archivo, para pruebas de extremo a extremo (T26).

Se activa con `CORREO_SIMULADO_ARCHIVO=/ruta/correos.jsonl`: cada correo se agrega como
una línea JSON con tipo, destinatario y enlace, para que la prueba lea el enlace de
verificación. Nunca debe usarse en producción.
"""

import json
import threading
from pathlib import Path

from app.domain.job_applications.entities import Encuentro


class EnviadorArchivo:
    def __init__(self, ruta: str) -> None:
        self._ruta = Path(ruta)
        self._candado = threading.Lock()

    def _guardar(self, tipo: str, correo: str, enlace: str, **datos: str) -> None:
        registro = {"tipo": tipo, "correo": correo, "enlace": enlace, **datos}
        linea = json.dumps(registro, ensure_ascii=False)
        with self._candado, self._ruta.open("a", encoding="utf-8") as archivo:
            archivo.write(linea + "\n")

    def enviar_verificacion(self, nombre: str, correo: str, enlace: str) -> None:
        self._guardar("verificacion", correo, enlace)

    def enviar_recuperacion(self, nombre: str, correo: str, enlace: str) -> None:
        self._guardar("recuperacion", correo, enlace)

    def enviar_no_seleccionado(self, nombre: str, correo: str, cargo: str, enlace: str) -> None:
        self._guardar("no_seleccionado", correo, enlace, cargo=cargo)

    def enviar_seleccionado(
        self, nombre: str, correo: str, cargo: str, encuentro: Encuentro, enlace: str
    ) -> None:
        self._guardar(
            "seleccionado",
            correo,
            enlace,
            cargo=cargo,
            direccion=encuentro.direccion,
            fecha=encuentro.fecha.isoformat(),
            hora=encuentro.hora.strftime("%H:%M"),
            telefono=encuentro.telefono,
        )
