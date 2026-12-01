"""Carga de variables de entorno desde `backend/.env` (T29).

Permite ejecutar la API, las migraciones y los comandos con un archivo `.env` local
(ver `.env.example`), sin dependencias adicionales. Las variables ya definidas en el
entorno tienen prioridad: en producción el proveedor de despliegue las define y el
archivo no se usa.

Formato: una variable por línea (`NOMBRE=valor`); se ignoran líneas vacías y
comentarios (`#`). Las comillas que rodean el valor se quitan.
"""

import os
from pathlib import Path

RUTA_ENV = Path(__file__).resolve().parents[1] / ".env"
_cargado = False


def cargar_archivo_env(ruta: Path = RUTA_ENV) -> None:
    global _cargado
    if _cargado and ruta == RUTA_ENV:
        return
    if ruta.is_file():
        for linea in ruta.read_text(encoding="utf-8").splitlines():
            linea = linea.strip()
            if not linea or linea.startswith("#") or "=" not in linea:
                continue
            nombre, valor = linea.split("=", 1)
            valor = valor.strip()
            if len(valor) >= 2 and valor[0] == valor[-1] and valor[0] in "\"'":
                valor = valor[1:-1]
            if nombre.strip() and valor:
                os.environ.setdefault(nombre.strip(), valor)
    if ruta == RUTA_ENV:
        _cargado = True
