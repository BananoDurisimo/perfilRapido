"""Prepara la base de datos al arrancar la API en un despliegue (T29).

1. Aplica las migraciones pendientes (`alembic upgrade head`).
2. Si están definidas ADMIN_CORREO y ADMIN_CONTRASENA y ese correo no existe, crea el
   primer administrador (ADMIN_NOMBRE es opcional). Si ya existe, no hace nada.

Pensado para el comando de inicio en Render, cuyo plan gratuito no ofrece consola:

    python -m app.interfaces.cli.preparar_despliegue && uvicorn app.main:app ...
"""

import os
from pathlib import Path

from alembic import command
from alembic.config import Config

from app.domain.users.entities import NombreRol, normalizar_correo
from app.domain.users.errors import CorreoYaRegistrado
from app.entorno import cargar_archivo_env
from app.infrastructure.database.repositorio_usuarios import RepositorioUsuariosSQL
from app.infrastructure.database.session import obtener_sesion
from app.infrastructure.security.contrasenas import HasherArgon2

PYPROJECT = Path(__file__).resolve().parents[3] / "pyproject.toml"


def aplicar_migraciones() -> None:
    command.upgrade(Config(toml_file=str(PYPROJECT)), "head")


def crear_administrador_inicial() -> str:
    correo = normalizar_correo(os.environ.get("ADMIN_CORREO", ""))
    contrasena = os.environ.get("ADMIN_CONTRASENA", "")
    if not correo or not contrasena:
        return "Sin ADMIN_CORREO y ADMIN_CONTRASENA: no se crea administrador."
    if len(contrasena) < 8:
        return "ADMIN_CONTRASENA debe tener al menos 8 caracteres: no se crea administrador."

    sesiones = obtener_sesion()
    sesion = next(sesiones)
    try:
        repo = RepositorioUsuariosSQL(sesion)
        if repo.buscar_por_correo(correo) is not None:
            return "El administrador inicial ya existe."
        nombre = os.environ.get("ADMIN_NOMBRE", "").strip() or "Administrador"
        repo.crear_interno(
            nombre, correo, HasherArgon2().hashear(contrasena), NombreRol.ADMINISTRADOR
        )
        repo.confirmar()
    except CorreoYaRegistrado:
        return "El administrador inicial ya existe."
    finally:
        sesiones.close()
    return "Administrador inicial creado."


def main() -> None:
    cargar_archivo_env()
    aplicar_migraciones()
    print(crear_administrador_inicial())


if __name__ == "__main__":
    main()
