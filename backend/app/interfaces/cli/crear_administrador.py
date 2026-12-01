"""Crea el primer administrador (T09).

Las cuentas internas solo las crea un administrador (RN-04), así que el primero se
crea desde la línea de comandos, con DATABASE_URL apuntando a la base:

    python -m app.interfaces.cli.crear_administrador --nombre "Nombre" --correo admin@dominio.com

La contraseña se pide por teclado (o se toma de ADMIN_CONTRASENA, por ejemplo en un
despliegue), nunca como argumento, para que no quede en el historial de la terminal.
"""

import argparse
import getpass
import os
import sys

from app.domain.users.entities import NombreRol, normalizar_correo
from app.domain.users.errors import CorreoYaRegistrado
from app.infrastructure.database.repositorio_usuarios import RepositorioUsuariosSQL
from app.infrastructure.database.session import obtener_sesion
from app.infrastructure.security.contrasenas import HasherArgon2


def _contrasena() -> str:
    contrasena = os.environ.get("ADMIN_CONTRASENA") or getpass.getpass("Contraseña: ")
    if len(contrasena) < 8:
        sys.exit("La contraseña debe tener al menos 8 caracteres.")
    return contrasena


def main(argumentos: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Crea un usuario administrador.")
    parser.add_argument("--nombre", required=True)
    parser.add_argument("--correo", required=True)
    args = parser.parse_args(argumentos)

    sesiones = obtener_sesion()
    sesion = next(sesiones)
    try:
        repo = RepositorioUsuariosSQL(sesion)
        repo.crear_interno(
            args.nombre.strip(),
            normalizar_correo(args.correo),
            HasherArgon2().hashear(_contrasena()),
            NombreRol.ADMINISTRADOR,
        )
        repo.confirmar()
    except CorreoYaRegistrado:
        sys.exit("Ya existe una cuenta con ese correo.")
    finally:
        sesiones.close()
    print("Administrador creado.")


if __name__ == "__main__":
    main()
